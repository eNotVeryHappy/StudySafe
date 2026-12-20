from __future__ import annotations

import json
import os
import re
from typing import Literal
from urllib.parse import urlparse

import httpx

from app.models import ExtractedScholarship, FetchResult

THAI_CHAR_RE = re.compile(r"[\u0e00-\u0e7f]")
URL_RE = re.compile(r"https?://[^\s<>\"')\]]+")
HANDLE_RE = re.compile(r"(?<!\w)@[A-Za-z0-9_.-]{3,}")

UPFRONT_FEE_RE = re.compile(
    r"(?:ค่าดำเนินการ|ค่ามัดจำ|ค่าจองสิทธิ์|โอนเงิน|ค่านายหน้า|ค่าหัวคิว|ค่าวีซ่า|ค่าทำวีซ่า|ค่าประกัน|ค่าเอกสาร|ค่าตั๋ว|"
    r"processing fee|registration fee|admin fee|deposit|reserve your seat|visa fee|agency fee|placement fee|broker fee)",
    re.IGNORECASE,
)
APPLICATION_FEE_POS_RE = re.compile(
    r"(?:ค่าสมัคร\s*\d|application fee\s*(?:of|:)?\s*[\$\d£€฿])",
    re.IGNORECASE,
)
NO_FEE_RE = re.compile(
    r"(?:ไม่มีค่าธรรมเนียม|ไม่มีค่าดำเนินการ|สมัครฟรี|ฟรีค่าสมัคร|no application fee|free to apply|no fee)",
    re.IGNORECASE,
)
# A money demand next to an amount ("โอนค่ามัดจำ 500 บาท", "deposit of $50") is an upfront fee
# even if the post also says "free to apply" somewhere else.
_MONEY_WORDS = (
    r"(?:ค่ามัดจำ|ค่าดำเนินการ|ค่าจองสิทธิ์|ค่านายหน้า|ค่าหัวคิว|ค่าวีซ่า|ค่าทำวีซ่า|ค่าประกัน|ค่าเอกสาร|ค่าตั๋ว|"
    r"โอนเงิน|โอน|มัดจำ|deposit|processing fee|registration fee|admin fee|visa fee|agency fee|placement fee|broker fee|transfer)"
)
_AMOUNT = r"(?:[\$£€฿]\s?\d[\d,.]*|\d[\d,.]*\s?(?:บาท|thb|baht|usd|dollars?|฿|k\b))"
MONEY_DEMAND_WITH_AMOUNT_RE = re.compile(
    rf"(?:{_MONEY_WORDS}[^\n]{{0,40}}?{_AMOUNT}|{_AMOUNT}[^\n]{{0,25}}?{_MONEY_WORDS})",
    re.IGNORECASE,
)
GUARANTEE_RE = re.compile(
    r"(?:การันตี|ได้ทุนแน่นอน|ได้วีซ่าแน่นอน|ได้งานแน่นอน|ผ่านแน่นอน|รับทุน\s*100%|guaranteed|100%\s*(?:guaranteed|scholarship|chance|visa))",
    re.IGNORECASE,
)
PRIVATE_CHAT_RE = re.compile(
    r"(?:แอดไลน์|ทักไลน์|ทักแชท|ติดต่อไลน์|ไลน์\s*:?\s*@|line\s*:?\s*@|line\s*oa|line\s*id|whatsapp|telegram|\bdm\b|ทัก\s*inbox|ติดต่อ\s*inbox)",
    re.IGNORECASE,
)
SENSITIVE_ID_RE = re.compile(
    r"(?:พาสปอร์ต|บัตรประชาชน|เลขบัญชี|passport|national\s*id|id\s*card|bank\s*account)",
    re.IGNORECASE,
)


def detect_language(text: str) -> Literal["th", "en"]:
    thai_count = len(THAI_CHAR_RE.findall(text))
    if thai_count >= 8:
        return "th"
    alpha_count = sum(1 for ch in text if ch.isalpha())
    if alpha_count > 0 and (thai_count / alpha_count) > 0.12:
        return "th"
    return "en"


def _domain_from_url(url: str) -> str | None:
    try:
        host = (urlparse(url).hostname or "").lower()
        return host[4:] if host.startswith("www.") else (host or None)
    except Exception:
        return None


def _extract_labeled_value(lines: list[str], labels: tuple[str, ...]) -> str | None:
    for line in lines:
        lower = line.lower()
        for lbl in labels:
            if lower.startswith(lbl.lower()):
                val = line[len(lbl):].lstrip(":：- ").strip()
                if val:
                    return val
    return None


def _same_or_sub(domain: str, target: str) -> bool:
    d, t = domain.lower().lstrip("."), target.lower().lstrip(".")
    return d == t or d.endswith("." + t)


def compute_apply_domains(urls: list[str], poster_domain: str | None) -> list[str]:
    """Domains the post points applicants to.

    Skips the poster's own page and links that are only references (news, encyclopedias).
    LINE, Google Forms, short links and look-alike sites all stay in: they are where the money goes.
    """
    from app.pipeline.poster import load_known_sources  # local import avoids a cycle

    sources = load_known_sources()
    reference_domains = list(sources.get("news_domains", [])) + list(sources.get("registry_domains", []))
    out: list[str] = []
    for url in urls:
        dom = _domain_from_url(url)
        if not dom:
            continue
        if poster_domain and (_same_or_sub(dom, poster_domain) or _same_or_sub(poster_domain, dom)):
            continue
        if any(_same_or_sub(dom, ref) for ref in reference_domains):
            continue
        if dom not in out:
            out.append(dom)
    return out


def detect_observation_flags(text: str) -> list[str]:
    flags: list[str] = []
    has_no_fee = bool(NO_FEE_RE.search(text))
    if MONEY_DEMAND_WITH_AMOUNT_RE.search(text):
        flags.append("upfront_fee")
    elif not has_no_fee and (UPFRONT_FEE_RE.search(text) or APPLICATION_FEE_POS_RE.search(text)):
        flags.append("upfront_fee")
    if GUARANTEE_RE.search(text):
        flags.append("guaranteed_award")
    if PRIVATE_CHAT_RE.search(text):
        flags.append("private_chat")
    if SENSITIVE_ID_RE.search(text):
        flags.append("sensitive_id")
    return flags


def _rule_based_extract(text: str, fetch_result: FetchResult | None = None) -> ExtractedScholarship:
    lang = detect_language(text)
    not_specified = "Not specified" if lang == "en" else "ไม่ระบุในโพสต์"
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    urls = URL_RE.findall(text)
    handles = HANDLE_RE.findall(text)

    # 1. Scholarship name
    name = _extract_labeled_value(lines, ("scholarship:", "program:", "ชื่อทุน:", "ทุน:"))
    if not name:
        if fetch_result and fetch_result.page_title:
            name = fetch_result.page_title
        elif lines:
            first = re.sub(r"^(?:URGENT!|ด่วน!|ข่าวดี!)\s*", "", lines[0], flags=re.IGNORECASE).strip()
            name = first[:140]
        else:
            name = not_specified

    # 2. Poster name & domain
    poster_line = _extract_labeled_value(
        lines, ("posted by:", "shared by:", "poster:", "ผู้โพสต์:", "แชร์โดย:", "เพจ:")
    )
    poster_domain = fetch_result.domain if (fetch_result and fetch_result.domain) else None
    poster_handle = fetch_result.social_handle if (fetch_result and fetch_result.social_handle) else None

    if poster_line:
        poster_urls = URL_RE.findall(poster_line)
        if not poster_domain and poster_urls:
            poster_domain = _domain_from_url(poster_urls[0])
        poster_name = re.sub(r"\(https?://[^)]+\)", "", poster_line).strip() or poster_line
    else:
        poster_name = poster_domain or (handles[0] if handles else not_specified)

    # The poster's page is known only from the fetched URL or a "Posted by" line. A bare link in
    # the body is a guess for the poster, and still counts as a place the post sends applicants.
    declared_poster_domain = poster_domain
    if not poster_domain and urls and not poster_line:
        poster_domain = _domain_from_url(urls[0])

    if not poster_handle and handles:
        poster_handle = handles[0]

    # 3. Provider
    provider = _extract_labeled_value(
        lines, ("provider:", "organizer:", "ผู้ให้ทุน:", "หน่วยงาน:", "สนับสนุนโดย:")
    )
    if not provider:
        # Check common known providers mentioned in free text
        lower_text = text.lower()
        for known in ("Chevening", "Fulbright", "DAAD", "MEXT", "Erasmus+", "OCSC", "ก.พ.", "Australia Awards"):
            if known.lower() in lower_text:
                provider = known
                break
    if not provider:
        provider = poster_name if poster_name != not_specified else not_specified

    # 4. Other fields
    amount = _extract_labeled_value(lines, ("amount:", "funding:", "value:", "มูลค่าทุน:", "จำนวนทุน:")) or not_specified
    eligibility = _extract_labeled_value(lines, ("eligibility:", "requirements:", "คุณสมบัติ:")) or not_specified
    how_to_apply = _extract_labeled_value(lines, ("how to apply:", "apply:", "วิธีสมัคร:", "การสมัคร:")) or not_specified
    deadline = _extract_labeled_value(lines, ("deadline:", "closing date:", "หมดเขตรับสมัคร:", "หมดเขต:", "ปิดรับสมัคร:")) or not_specified
    fees = _extract_labeled_value(lines, ("fees:", "fee:", "application fee:", "ค่าสมัคร:", "ค่าธรรมเนียม:"))

    if not fees:
        if NO_FEE_RE.search(text):
            fees = "Free to apply (no application fee)" if lang == "en" else "สมัครฟรี (ไม่มีค่าธรรมเนียม)"
        else:
            fee_match = re.search(
                r"((?:ค่าดำเนินการ|ค่าสมัคร|ค่ามัดจำ|processing fee|registration fee|application fee)[^.\n]{0,60})",
                text,
                re.IGNORECASE,
            )
            fees = fee_match.group(1).strip() if fee_match else not_specified

    return ExtractedScholarship(
        apply_domains=compute_apply_domains(urls, declared_poster_domain),
        name=name,
        provider=provider,
        poster_name=poster_name,
        poster_domain=poster_domain,
        poster_handle=poster_handle,
        deadline=deadline,
        amount=amount,
        eligibility=eligibility,
        how_to_apply=how_to_apply,
        fees=fees,
        detected_lang=lang,
        observation_flags=detect_observation_flags(text),
        urls_mentioned=urls,
    )


async def _llm_extract(text: str, lang: Literal["th", "en"]) -> dict | None:
    """Optional structured extraction via Gemini or OpenAI when API keys are configured."""
    prompt = (
        "Extract scholarship post fields into strict JSON with keys: "
        "name, provider, poster_name, deadline, amount, eligibility, how_to_apply, fees. "
        "If a field is missing, set it to 'Not specified'. Do not judge or add verdicts.\n\n"
        f"Text:\n{text[:6000]}"
    )

    gemini_key = os.getenv("GEMINI_API_KEY", "").strip()
    if gemini_key:
        try:
            url = (
                "https://generativelanguage.googleapis.com/v1beta/models/"
                f"gemini-2.5-flash:generateContent?key={gemini_key}"
            )
            payload = {
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": {"responseMimeType": "application/json"},
            }
            async with httpx.AsyncClient(timeout=15.0) as client:
                resp = await client.post(url, json=payload)
                if resp.status_code == 200:
                    data = resp.json()
                    raw = data["candidates"][0]["content"]["parts"][0]["text"]
                    return json.loads(raw)
        except Exception:
            pass

    openai_key = os.getenv("OPENAI_API_KEY", "").strip()
    if openai_key:
        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                resp = await client.post(
                    "https://api.openai.com/v1/chat/completions",
                    headers={"Authorization": f"Bearer {openai_key}"},
                    json={
                        "model": "gpt-4o-mini",
                        "response_format": {"type": "json_object"},
                        "messages": [{"role": "user", "content": prompt}],
                    },
                )
                if resp.status_code == 200:
                    raw = resp.json()["choices"][0]["message"]["content"]
                    return json.loads(raw)
        except Exception:
            pass

    return None


async def extract_scholarship_info(
    text: str,
    fetch_result: FetchResult | None = None,
) -> ExtractedScholarship:
    """Extract structured scholarship details and observation flags."""
    extracted = _rule_based_extract(text, fetch_result=fetch_result)
    llm_data = await _llm_extract(text, extracted.detected_lang)
    if isinstance(llm_data, dict):
        for field in ("name", "provider", "poster_name", "deadline", "amount", "eligibility", "how_to_apply", "fees"):
            val = llm_data.get(field)
            if isinstance(val, str) and val.strip() and val.strip().lower() != "not specified":
                if getattr(extracted, field) in ("Not specified", "ไม่ระบุในโพสต์"):
                    setattr(extracted, field, val.strip())
    return extracted
