from __future__ import annotations

import base64
import json
import os
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path
from typing import Literal

import httpx

from app.models import ExtractedScholarship, PosterIdentity, PosterType
from app.pipeline import demo_cache

KNOWN_SOURCES_PATH = Path(__file__).resolve().parent.parent / "data" / "known_sources.json"
VERIFIED_SOURCES_PATH = Path(__file__).resolve().parent.parent / "data" / "verified_sources.txt"


@lru_cache(maxsize=1)
def load_known_sources() -> dict:
    with KNOWN_SOURCES_PATH.open("r", encoding="utf-8") as fh:
        return json.load(fh)


@lru_cache(maxsize=1)
def load_verified_sources() -> tuple[str, ...]:
    with VERIFIED_SOURCES_PATH.open("r", encoding="utf-8") as fh:
        return tuple(
            line.strip().lower()
            for line in fh
            if line.strip() and not line.lstrip().startswith("#")
        )


def _domain_matches(domain: str, target: str) -> bool:
    d = domain.lower().lstrip(".")
    t = target.lower().lstrip(".")
    return d == t or d.endswith("." + t)


def classify_poster(poster_domain: str | None) -> PosterType:
    if not poster_domain:
        return "unknown_account_or_site"

    sources = load_known_sources()
    domain = poster_domain.lower().strip()

    for prov in sources.get("official_providers", []):
        for d in prov.get("domains", []):
            if _domain_matches(domain, d):
                return "official_provider"

    for tld in sources.get("official_tlds", []):
        if domain.endswith(tld.lower()):
            return "official_provider"

    for agg in sources.get("known_aggregators", []):
        if _domain_matches(domain, agg):
            return "known_agency_or_aggregator"

    return "unknown_account_or_site"


def _poster_type_label(ptype: PosterType, lang: Literal["th", "en"]) -> str:
    labels = {
        "official_provider": {
            "en": "Official provider",
            "th": "ผู้ให้ทุนทางการ",
        },
        "known_agency_or_aggregator": {
            "en": "Known agency or scholarship aggregator",
            "th": "เพจ/เว็บไซต์รวบรวมทุนหรือเอเจนซี่ที่รู้จัก",
        },
        "unknown_account_or_site": {
            "en": "Unknown account or unverified website",
            "th": "บัญชีหรือเว็บไซต์ที่ไม่ทราบตัวตนแน่ชัด",
        },
    }
    return labels[ptype][lang]


async def lookup_rdap_age(domain: str | None, lang: Literal["th", "en"]) -> str:
    if not domain:
        return "Not applicable (no domain found)" if lang == "en" else "ไม่พบโดเมนสำหรับตรวจสอบ"

    sources = load_known_sources()
    for social in sources.get("social_domains", []):
        if _domain_matches(domain, social):
            return (
                "Social media platform domain (account age not exposed via RDAP)"
                if lang == "en"
                else "โดเมนแพลตฟอร์มโซเชียล (ไม่สามารถดูอายุบัญชีผ่าน RDAP ได้)"
            )

    rdap = demo_cache.get("rdap", domain)
    if rdap is None:
        rdap = await _rdap_registration(domain)
        if rdap.get("status") != "error":
            demo_cache.record("rdap", domain, rdap)

    status = rdap.get("status")
    if status == "error":
        return (
            "Domain age unavailable (RDAP lookup timed out or offline)"
            if lang == "en"
            else "ไม่สามารถตรวจสอบอายุโดเมนได้ในขณะนี้"
        )
    if status == 404:
        return (
            f"No RDAP registration record found for {domain}"
            if lang == "en"
            else f"ไม่พบข้อมูลการจดทะเบียนโดเมน {domain} ในระบบ RDAP"
        )
    if status != 200:
        return (
            f"RDAP lookup returned HTTP {status}"
            if lang == "en"
            else f"ไม่สามารถตรวจสอบอายุโดเมนได้ (HTTP {status})"
        )
    raw_date = rdap.get("registered")
    if not raw_date:
        return (
            "RDAP record found, registration date not listed"
            if lang == "en"
            else "พบข้อมูล RDAP แต่ไม่ระบุวันที่จดทะเบียน"
        )
    try:
        dt = datetime.fromisoformat(raw_date.replace("Z", "+00:00"))
    except ValueError:
        return f"Registered {raw_date}"
    days = (datetime.now(timezone.utc) - dt).days
    years = days // 365
    if lang == "en":
        return f"Registered {dt.strftime('%Y-%m-%d')} (~{years}y / {days}d ago)"
    return f"จดทะเบียนเมื่อ {dt.strftime('%Y-%m-%d')} (~{years} ปี / {days} วัน)"


async def _rdap_registration(domain: str) -> dict:
    """Ask rdap.org when a domain was registered. Returns {"status": 200|404|<code>|"error", "registered": str|None}."""
    try:
        async with httpx.AsyncClient(timeout=5.0, follow_redirects=True) as client:
            resp = await client.get(f"https://rdap.org/domain/{domain}")
            if resp.status_code != 200:
                return {"status": resp.status_code, "registered": None}
            for ev in resp.json().get("events", []):
                if ev.get("eventAction") == "registration" and ev.get("eventDate"):
                    return {"status": 200, "registered": ev["eventDate"]}
            return {"status": 200, "registered": None}
    except Exception:
        return {"status": "error", "registered": None}


async def check_url_reputation(url_or_domain: str | None, lang: Literal["th", "en"]) -> str:
    if not url_or_domain:
        return (
            "Not checked (no URL provided)"
            if lang == "en"
            else "ยังไม่ได้ตรวจสอบ (ไม่มี URL)"
        )

    target_url = (
        url_or_domain
        if url_or_domain.startswith(("http://", "https://"))
        else f"https://{url_or_domain}"
    )

    gsb_key = os.getenv("GOOGLE_SAFE_BROWSING_API_KEY", "").strip()
    vt_key = os.getenv("VIRUSTOTAL_API_KEY", "").strip()

    if not gsb_key and not vt_key:
        return (
            "Not checked (API key not configured)"
            if lang == "en"
            else "ยังไม่ได้ตรวจสอบ (ไม่ได้ตั้งค่า API key)"
        )

    findings: list[str] = []

    if gsb_key:
        try:
            async with httpx.AsyncClient(timeout=6.0) as client:
                resp = await client.post(
                    f"https://safebrowsing.googleapis.com/v4/threatMatches:find?key={gsb_key}",
                    json={
                        "client": {"clientId": "studysafe", "clientVersion": "0.1"},
                        "threatInfo": {
                            "threatTypes": ["MALWARE", "SOCIAL_ENGINEERING", "UNWANTED_SOFTWARE"],
                            "platformTypes": ["ANY_PLATFORM"],
                            "threatEntryTypes": ["URL"],
                            "threatEntries": [{"url": target_url}],
                        },
                    },
                )
                if resp.status_code == 200:
                    matches = resp.json().get("matches", [])
                    if matches:
                        types = ", ".join(m.get("threatType", "FLAGGED") for m in matches)
                        findings.append(f"Google Safe Browsing: flagged ({types})")
                    else:
                        findings.append("Google Safe Browsing: no matches found")
        except Exception:
            findings.append("Google Safe Browsing: lookup failed")

    if vt_key:
        try:
            url_id = base64.urlsafe_b64encode(target_url.encode()).decode().rstrip("=")
            async with httpx.AsyncClient(timeout=6.0) as client:
                resp = await client.get(
                    f"https://www.virustotal.com/api/v3/urls/{url_id}",
                    headers={"x-apikey": vt_key},
                )
                if resp.status_code == 200:
                    stats = resp.json()["data"]["attributes"]["last_analysis_stats"]
                    mal = stats.get("malicious", 0)
                    susp = stats.get("suspicious", 0)
                    findings.append(f"VirusTotal: {mal} malicious, {susp} suspicious engines")
                else:
                    findings.append(f"VirusTotal: HTTP {resp.status_code}")
        except Exception:
            findings.append("VirusTotal: lookup failed")

    return " | ".join(findings) if findings else "Not checked (API key not configured)"


async def identify_poster(
    extracted: ExtractedScholarship,
    lang: Literal["th", "en"],
) -> PosterIdentity:
    ptype = classify_poster(extracted.poster_domain)
    domain_or_account = (
        extracted.poster_domain
        or extracted.poster_handle
        or ("Not specified" if lang == "en" else "ไม่ระบุ")
    )
    age_info = await lookup_rdap_age(extracted.poster_domain, lang)
    rep_target = extracted.poster_domain or (extracted.urls_mentioned[0] if extracted.urls_mentioned else None)
    rep_status = await check_url_reputation(rep_target, lang)

    return PosterIdentity(
        name=extracted.poster_name,
        domain_or_account=domain_or_account,
        age_info=age_info,
        poster_type=ptype,
        poster_type_label=_poster_type_label(ptype, lang),
        reputation_status=rep_status,
    )
