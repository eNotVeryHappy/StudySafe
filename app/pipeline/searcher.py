from __future__ import annotations

import asyncio
import re
from typing import Literal
from urllib.parse import urlparse

from ddgs import DDGS

from app.models import (
    ExtractedScholarship,
    OfficialSourceResult,
    SourceComparisonRow,
    SourceType,
    TrackRecordItem,
)
from app.pipeline.extractor import _rule_based_extract
from app.pipeline.fetcher import extract_domain, fetch_url
from app.pipeline.poster import _domain_matches, load_known_sources, load_verified_sources

SOURCE_TYPE_LABELS: dict[SourceType, dict[str, str]] = {
    "official_site": {"en": "Official Site", "th": "เว็บไซต์ทางการ"},
    "government": {"en": "Government", "th": "หน่วยงานรัฐ"},
    "university": {"en": "University", "th": "มหาวิทยาลัย"},
    "foundation": {"en": "Foundation", "th": "มูลนิธิ / องค์กร"},
    "news": {"en": "News", "th": "สื่อข่าว"},
    "registry": {"en": "Registry / Directory", "th": "ทำเนียบ / ฐานข้อมูล"},
}

GOV_TLDS = (".go.th", ".gov", ".gov.uk", ".go.jp", ".gov.au", ".gov.sg", ".go.kr")
UNI_TLDS = (".ac.th", ".edu", ".ac.uk", ".ac.jp", ".edu.au", ".edu.sg", ".edu.my", ".ac.kr", ".edu.cn", ".edu.tw")


def _comparison_status(post_value: str, source_value: str, not_specified: set[str], not_found: str) -> str:
    if post_value.strip().lower() in {value.lower() for value in not_specified}:
        return "post_missing"
    if source_value == not_found:
        return "source_missing"

    def normalize(value: str) -> str:
        return re.sub(r"[^\w฿$£€]+", " ", value.casefold()).strip()

    post = normalize(post_value)
    source = normalize(source_value)
    post_has_thai = bool(re.search(r"[\u0e00-\u0e7f]", post_value))
    source_has_thai = bool(re.search(r"[\u0e00-\u0e7f]", source_value))
    if post_has_thai != source_has_thai:
        return "needs_review"
    if post == source or post in source or source in post:
        return "match"
    post_tokens = set(post.split())
    source_tokens = set(source.split())
    similarity = len(post_tokens & source_tokens) / max(1, len(post_tokens | source_tokens))
    return "match" if similarity >= 0.72 else "mismatch"


def is_independent_source(
    url: str,
    poster_domain: str | None,
    poster_handle: str | None = None,
) -> bool:
    """Ensure a candidate source is NOT controlled by the poster and NOT a social media wall."""
    domain = extract_domain(url)
    if not domain:
        return False

    if poster_domain:
        pd = poster_domain.lower().strip()
        if pd.startswith("www."):
            pd = pd[4:]
        if domain == pd or domain.endswith("." + pd) or pd.endswith("." + domain):
            return False

    sources = load_known_sources()
    for social in sources.get("social_domains", []):
        if _domain_matches(domain, social):
            return False

    for agg in sources.get("known_aggregators", []):
        if _domain_matches(domain, agg):
            return False

    if poster_handle:
        clean_handle = poster_handle.lstrip("@").lower()
        if clean_handle and clean_handle in url.lower():
            return False

    return True


def classify_source_type(url: str) -> SourceType | None:
    """Classify an independent URL into one of the allowed source types, or None if unrecognized."""
    domain = extract_domain(url)
    if not domain:
        return None

    sources = load_known_sources()

    for prov in sources.get("official_providers", []):
        for d in prov.get("domains", []):
            if _domain_matches(domain, d):
                return prov.get("source_type", "official_site")

    for tld in GOV_TLDS:
        if domain.endswith(tld):
            return "government"

    for tld in UNI_TLDS:
        if domain.endswith(tld):
            return "university"

    if domain.endswith(".or.th"):
        return "foundation"

    for nd in sources.get("news_domains", []):
        if _domain_matches(domain, nd):
            return "news"

    for rd in sources.get("registry_domains", []):
        if _domain_matches(domain, rd):
            return "registry"

    return None


def is_verified_source(url: str) -> bool:
    domain = extract_domain(url)
    return bool(domain) and any(_domain_matches(domain, trusted) for trusted in load_verified_sources())


def _ddgs_search_sync(query: str, max_results: int = 6) -> list[dict]:
    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=max_results))
            return results or []
    except Exception:
        return []


async def search_independent_sources(
    extracted: ExtractedScholarship,
    lang: Literal["th", "en"],
) -> tuple[OfficialSourceResult, list[TrackRecordItem]]:
    """Find official scholarship page (Section B) and provider track record (Section C)."""
    name = extracted.name
    provider = extracted.provider
    not_specified_vals = {"Not specified", "ไม่ระบุในโพสต์"}

    # Build targeted search queries
    queries: list[str] = []
    if name not in not_specified_vals:
        short_name = " ".join(name.split()[:7])
        if provider not in not_specified_vals and provider.lower() not in short_name.lower():
            queries.append(f'"{short_name}" {provider} official scholarship')
        else:
            queries.append(f"{short_name} official scholarship")

    if provider not in not_specified_vals:
        queries.append(f"{provider} scholarship ทุนการศึกษา")

    raw_results: list[dict] = []
    for q in queries[:2]:
        res = await asyncio.to_thread(_ddgs_search_sync, q, 6)
        raw_results.extend(res)

    # Also consider independent official URLs explicitly referenced in the post (never the poster's own domain)
    for mentioned_url in extracted.urls_mentioned:
        if is_independent_source(mentioned_url, extracted.poster_domain, extracted.poster_handle):
            stype = classify_source_type(mentioned_url)
            if stype in ("official_site", "government", "university", "foundation"):
                raw_results.append(
                    {
                        "title": f"{extracted.provider} Official Page",
                        "href": mentioned_url,
                        "body": "",
                    }
                )

    seen_urls: set[str] = set()
    official_candidates: list[tuple[str, str, SourceType, bool]] = []
    track_record: list[TrackRecordItem] = []

    for item in raw_results:
        url = (item.get("href") or item.get("link") or "").strip()
        title = (item.get("title") or url).strip()
        snippet = (item.get("body") or item.get("snippet") or "").strip()
        if not url or url in seen_urls:
            continue
        seen_urls.add(url)

        if not is_independent_source(url, extracted.poster_domain, extracted.poster_handle):
            continue

        stype = classify_source_type(url)
        if stype is None:
            continue

        if stype in ("official_site", "government", "university", "foundation"):
            official_candidates.append((url, title, stype, is_verified_source(url)))

        track_record.append(
            TrackRecordItem(
                title=title[:140],
                url=url,
                source_type=stype,
                source_type_label=SOURCE_TYPE_LABELS[stype][lang],
                snippet=snippet[:220],
            )
        )

    # Build Section B
    if not official_candidates:
        section_b = OfficialSourceResult(
            found=False,
            confidence_score=0,
            confidence_reason=(
                "No official source candidate was found."
                if lang == "en"
                else "ไม่พบแหล่งข้อมูลทางการที่ตรงกัน"
            ),
            note=(
                "No official page found for this scholarship or provider in independent sources."
                if lang == "en"
                else "ไม่พบหน้าเว็บไซต์ทางการของทุนหรือผู้ให้ทุนนี้ในแหล่งข้อมูลอิสระ"
            ),
        )
        return section_b, track_record[:6]

    # Prefer a domain in the curated list. If none appears in search results,
    # retain a recognized official-looking candidate and score it lower.
    off_url, off_title, off_type, verified = next(
        (candidate for candidate in official_candidates if candidate[3]),
        official_candidates[0],
    )
    fetch_res = await fetch_url(off_url)

    field_labels = {
        "deadline": "Deadline" if lang == "en" else "วันหมดเขตรับสมัคร",
        "amount": "Amount" if lang == "en" else "มูลค่าทุน",
        "eligibility": "Eligibility" if lang == "en" else "คุณสมบัติ",
        "fees": "Fees" if lang == "en" else "ค่าธรรมเนียม / ค่าสมัคร",
    }

    if fetch_res.success and fetch_res.raw_text:
        off_ext = _rule_based_extract(fetch_res.raw_text, fetch_result=fetch_res)
        not_found_str = "Not listed on page" if lang == "en" else "ไม่พบข้อมูลในหน้าเว็บ"

        def _pick(val: str) -> str:
            return not_found_str if val in not_specified_vals else val

        comparison_pairs = [
            ("deadline", extracted.deadline, off_ext.deadline),
            ("amount", extracted.amount, off_ext.amount),
            ("eligibility", extracted.eligibility, off_ext.eligibility),
            ("fees", extracted.fees, off_ext.fees),
        ]
        comparison_rows = [
            SourceComparisonRow(
                field=field_labels[key],
                post_says=post_value,
                official_says=_pick(source_value),
                status=_comparison_status(post_value, _pick(source_value), not_specified_vals, not_found_str),
            )
            for key, post_value, source_value in comparison_pairs
        ]
        details_found = sum(row.status == "match" for row in comparison_rows)
        details_differ = sum(row.status == "mismatch" for row in comparison_rows)
        details_review = sum(row.status in ("post_missing", "source_missing", "needs_review") for row in comparison_rows)
        note = (
            f"{'Verified ' if verified else 'Unlisted '}source ({urlparse(off_url).hostname}); {details_found}/4 key details found."
            if lang == "en"
            else f"{'แหล่งที่ยืนยันแล้ว' if verified else 'แหล่งที่ยังไม่อยู่ในรายการ'} ({urlparse(off_url).hostname}); พบข้อมูลสำคัญ {details_found}/4 รายการ"
        )
    else:
        unavailable = (
            "Official page found; automated text comparison unavailable"
            if lang == "en"
            else "พบเว็บไซต์ทางการ แต่ไม่สามารถดึงข้อความมาเปรียบเทียบอัตโนมัติได้"
        )
        comparison_rows = [
            SourceComparisonRow(field=field_labels["deadline"], post_says=extracted.deadline, official_says=unavailable),
            SourceComparisonRow(field=field_labels["amount"], post_says=extracted.amount, official_says=unavailable),
            SourceComparisonRow(field=field_labels["eligibility"], post_says=extracted.eligibility, official_says=unavailable),
            SourceComparisonRow(field=field_labels["fees"], post_says=extracted.fees, official_says=unavailable),
        ]
        details_found = 0
        details_differ = 0
        details_review = 4
        note = unavailable

    confidence_score = (40 if verified else 15) + (20 if fetch_res.success and fetch_res.raw_text else 0)
    confidence_score = max(0, min(100, confidence_score + 10 * details_found - 10 * details_differ))
    confidence_reason = (
        f"{'Listed verified domain' if verified else 'Domain not in verified list'}; "
        f"page {'readable' if fetch_res.success and fetch_res.raw_text else 'not readable'}; "
        f"{details_found} match, {details_differ} differ, and {details_review} need review. This is an evidence score, not a probability."
        if lang == "en"
        else f"{'โดเมนอยู่ในรายการแหล่งที่ยืนยันแล้ว' if verified else 'โดเมนไม่อยู่ในรายการแหล่งที่ยืนยัน'}; "
        f"{'อ่านหน้าเว็บได้' if fetch_res.success and fetch_res.raw_text else 'อ่านหน้าเว็บไม่ได้'}; "
        f"ข้อมูลตรงกัน {details_found} รายการ ไม่ตรงกัน {details_differ} รายการ และต้องตรวจเพิ่ม {details_review} รายการ คะแนนนี้ไม่ใช่ความน่าจะเป็น"
    )
    note = f"{note} {confidence_reason}"

    section_b = OfficialSourceResult(
        found=True,
        url=off_url,
        title=fetch_res.page_title or off_title,
        source_type=off_type,
        verified_source=verified,
        confidence_score=confidence_score,
        confidence_reason=confidence_reason,
        comparison_rows=comparison_rows,
        note=note,
    )
    return section_b, track_record[:6]
