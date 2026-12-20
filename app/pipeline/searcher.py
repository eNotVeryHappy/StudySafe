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
from app.pipeline import demo_cache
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
def provider_for_domain(domain: str | None) -> dict | None:
    """The curated official provider entry that owns this domain, if any."""
    if not domain:
        return None
    for prov in load_known_sources().get("official_providers", []):
        if any(_domain_matches(domain, d) for d in prov.get("domains", [])):
            return prov
    return None


def providers_named_in(extracted: ExtractedScholarship) -> list[dict]:
    """Curated providers whose name or alias appears in the post's scholarship name or provider."""
    haystack = f"{extracted.name} {extracted.provider}".lower()
    matched: list[dict] = []
    for prov in load_known_sources().get("official_providers", []):
        aliases = [prov.get("name", "")] + list(prov.get("aliases", []))
        if any(a and a.lower() in haystack for a in aliases):
            matched.append(prov)
    return matched


def official_domains_for(extracted: ExtractedScholarship, official_url: str | None) -> list[str]:
    """Domains an applicant should end up on: the named provider's domains plus the official page found."""
    domains: list[str] = []
    for prov in providers_named_in(extracted):
        for d in prov.get("domains", []):
            if d not in domains:
                domains.append(d)
    if official_url:
        found = extract_domain(official_url)
        prov = provider_for_domain(found)
        for d in (prov.get("domains", []) if prov else [found]):
            if d not in domains:
                domains.append(d)
    return domains


def apply_channel_matches(apply_domains: list[str], official_domains: list[str]) -> bool | None:
    """True if every apply link is on an official domain, False if any is not, None if nothing to compare."""
    if not apply_domains or not official_domains:
        return None
    return all(any(_domain_matches(a, o) for o in official_domains) for a in apply_domains)


def find_official_apply_url(
    page_links: list[dict[str, str]],
    official_domains: list[str],
    source_url: str | None = None,
    post_how_to_apply: str | None = None,
    post_urls: list[str] | None = None,
) -> str | None:
    """Choose a likely apply link only when its HTTPS destination stays on an official domain."""
    candidates: list[tuple[int, str]] = []
    if source_url:
        source = urlparse(source_url)
        source_domain = extract_domain(source_url)
        if (
            source.scheme == "https"
            and source_domain
            and any(_domain_matches(source_domain, domain) for domain in official_domains)
            and re.search(r"(?:^|/)(?:apply(?:-now)?|applications?)(?:/|$)", source.path, re.IGNORECASE)
        ):
            candidates.append((4, source_url))

    source_post_urls = {url.rstrip(".,;:") for url in (post_urls or [])}
    for url in re.findall(r"https?://[^\s<>\]\[\)\}\"']+", post_how_to_apply or ""):
        url = url.rstrip(".,;:")
        if url not in source_post_urls:
            continue
        parsed = urlparse(url)
        domain = extract_domain(url)
        if (
            parsed.scheme == "https"
            and domain
            and any(_domain_matches(domain, official_domain) for official_domain in official_domains)
        ):
            candidates.append((2, url))

    for item in page_links:
        url = item.get("url", "").strip()
        parsed = urlparse(url)
        domain = extract_domain(url)
        if parsed.scheme != "https" or not domain:
            continue
        if not any(_domain_matches(domain, official_domain) for official_domain in official_domains):
            continue

        label = item.get("label", "").casefold()
        path = parsed.path.casefold()
        if re.search(r"\bapply(?:\s+now)?\b|สมัคร(?:เลย)?|ยื่นสมัคร", label):
            score = 3
        elif re.search(r"(?:^|/)apply(?:-now)?(?:/|$)|สมัคร|ยื่นสมัคร", path):
            score = 2
        elif re.search(r"\bapplications?\b|ใบสมัคร", label) or re.search(
            r"(?:^|/)applications?(?:/|$)", path
        ):
            score = 1
        else:
            continue
        candidates.append((score, url))

    return max(candidates, default=(0, None), key=lambda candidate: candidate[0])[1]


_GENERIC_WORDS = {
    "scholarship", "scholarships", "programme", "program", "official", "fully", "funded", "master's",
    "masters", "degree", "university", "government", "study", "abroad", "apply", "application",
    "ทุน", "ทุนการศึกษา", "รับสมัคร", "เปิดรับสมัคร", "ทุนรัฐบาล", "ปริญญาโท", "ปริญญาตรี",
}


def _name_keywords(extracted: ExtractedScholarship) -> list[str]:
    """Distinctive words from the post's scholarship name and provider, for matching search results."""
    not_specified = {"not specified", "ไม่ระบุในโพสต์"}
    words: list[str] = []
    for field in (extracted.name, extracted.provider):
        if not field or field.lower() in not_specified:
            continue
        for w in re.split(r"[\s/()\[\],:;\-\u2014|]+", field.lower()):
            w = w.strip(".'\"")
            if len(w) < 3 or w.startswith("@") or w.isdigit() or w in _GENERIC_WORDS or w in words:
                continue
            if re.fullmatch(r"\d{4}(?:/\d{2,4})?", w):
                continue
            words.append(w)
    return words


def result_is_about_post(url: str, title: str, snippet: str, extracted: ExtractedScholarship) -> bool:
    """A search result may stand as the official page only if it is about this post's scholarship.

    It must sit on a curated domain of a provider the post names, or its title and snippet must
    share distinctive words with the post's scholarship name or provider. Any .ac.th or .go.th
    page that a search happens to return is not enough.
    """
    domain = extract_domain(url)
    for prov in providers_named_in(extracted):
        if any(_domain_matches(domain, d) for d in prov.get("domains", [])):
            return True
    keywords = _name_keywords(extracted)
    if not keywords:
        return False
    text = f"{title} {snippet}".lower()
    hits = sum(1 for k in keywords if k in text)
    return hits >= min(2, len(keywords))


def _ddgs_search_sync(query: str, max_results: int = 6) -> list[dict]:
    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=max_results))
            return results or []
    except Exception:
        return []


def search_web(query: str, max_results: int = 6) -> list[dict]:
    """Web search, served from the saved demo cache when demo mode is on."""
    cached = demo_cache.get("search", query)
    if cached is not None:
        return cached
    results = _ddgs_search_sync(query, max_results)
    demo_cache.record("search", query, results)
    return results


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
        res = await asyncio.to_thread(search_web, q, 6)
        raw_results.extend(res)

    # Links pasted in the post are NOT evidence: a scammer can paste chevening.org as bait.
    # Only independent search results count. A pasted official link counts only if search finds it too.

    # A poster on a curated official-provider domain (e.g. studyinjapan.go.jp) may be matched by
    # independent search results on its own domain: the search engine, not the poster, found them.
    poster_is_curated = bool(extracted.poster_domain) and provider_for_domain(extracted.poster_domain) is not None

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
            on_curated_poster = poster_is_curated and _domain_matches(
                extract_domain(url), extracted.poster_domain or ""
            )
            if not on_curated_poster:
                continue

        stype = classify_source_type(url)
        if stype is None:
            continue

        if stype in ("official_site", "government", "university", "foundation"):
            if result_is_about_post(url, title, snippet, extracted):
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
        official_domains = official_domains_for(extracted, None)
        apply_matches = apply_channel_matches(extracted.apply_domains, official_domains)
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
            apply_channel_matches=apply_matches,
            official_domains=official_domains,
        )
        return section_b, track_record[:6]

    # Prefer a domain in the curated list. If none appears in search results,
    # retain a recognized official-looking candidate and score it lower.
    off_url, off_title, off_type, verified = next(
        (candidate for candidate in official_candidates if candidate[3]),
        official_candidates[0],
    )
    official_domains = official_domains_for(extracted, off_url)
    apply_matches = apply_channel_matches(extracted.apply_domains, official_domains)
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
        apply_channel_matches=apply_matches,
        official_domains=official_domains,
        page_image_url=fetch_res.page_image_url if verified else None,
        page_image_alt=fetch_res.page_image_alt if verified else None,
        official_apply_url=(
            find_official_apply_url(
                fetch_res.page_links,
                official_domains,
                off_url,
                extracted.how_to_apply,
                extracted.urls_mentioned,
            )
            if verified
            else None
        ),
    )
    return section_b, track_record[:6]
