from __future__ import annotations

import asyncio
import json
import re
import socket
from pathlib import Path
from unittest.mock import AsyncMock, patch

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.models import FetchResult
from app.pipeline.extractor import detect_language, extract_scholarship_info
from app.pipeline.fetcher import _extract_page_image, _extract_page_links, validate_url_safe
from app.pipeline.poster import classify_poster
from app.pipeline.searcher import classify_source_type, find_official_apply_url, is_independent_source

DEMOS_PATH = Path(__file__).resolve().parent.parent / "app" / "data" / "demo_posts.json"
with DEMOS_PATH.open("r", encoding="utf-8") as fh:
    DEMOS = json.load(fh)["demos"]


def test_extract_page_image_resolves_official_page_metadata():
    from bs4 import BeautifulSoup

    soup = BeautifulSoup(
        '<meta property="og:image" content="/media/scholarship.webp">'
        '<meta property="og:image:alt" content="Previous scholarship recipients">',
        "html.parser",
    )
    image_url, image_alt = _extract_page_image(soup, "https://www.chevening.org/scholarships/")
    assert image_url == "https://www.chevening.org/media/scholarship.webp"
    assert image_alt == "Previous scholarship recipients"


def test_extract_page_image_rejects_non_web_urls():
    from bs4 import BeautifulSoup

    soup = BeautifulSoup('<meta property="og:image" content="data:image/png;base64,abc">', "html.parser")
    assert _extract_page_image(soup, "https://www.chevening.org/scholarships/") == (None, None)


def test_extract_page_links_keeps_likely_apply_links():
    from bs4 import BeautifulSoup

    soup = BeautifulSoup(
        '<a href="/apply/">Apply now</a><a href="/about/">About us</a>',
        "html.parser",
    )
    assert _extract_page_links(soup, "https://www.chevening.org/scholarships/") == [
        {"url": "https://www.chevening.org/apply/", "label": "Apply now"}
    ]


def test_source_image_proxy_rejects_unverified_sources_without_fetching():
    client = TestClient(app)
    response = client.get(
        "/api/source-image",
        params={
            "image_url": "https://example.net/scholarship.png",
            "source_url": "https://example.net/scholarships/",
        },
    )
    assert response.status_code == 404


def test_official_apply_url_requires_verified_domain():
    links = [
        {"url": "https://apply.chevening.org/start", "label": "Apply now"},
        {"url": "https://chevening-apply.example/start", "label": "Apply now"},
    ]
    assert find_official_apply_url(links, ["chevening.org"]) == "https://apply.chevening.org/start"
    assert find_official_apply_url([], ["chevening.org"], "https://chevening.org/scholarships/") is None
    assert find_official_apply_url([], ["chevening.org"], "https://chevening.org/apply/") == "https://chevening.org/apply/"
    assert find_official_apply_url(
        [],
        ["chevening.org"],
        "https://chevening.org/scholarships/",
        "Apply at https://www.chevening.org/apply/",
        ["https://www.chevening.org/apply/"],
    ) == "https://www.chevening.org/apply/"
    assert find_official_apply_url(
        [],
        ["chevening.org"],
        "https://chevening.org/scholarships/",
        "Apply at https://chevening-apply.example/",
        ["https://chevening-apply.example/"],
    ) is None


def test_ssrf_blocks_private_loopback_and_schemes():
    blocked_urls = [
        "http://127.0.0.1:8000/",
        "http://localhost/admin",
        "http://10.0.0.1/secret",
        "http://169.254.169.254/latest/meta-data/",
        "http://192.168.1.10/",
        "http://172.16.0.5/",
        "file:///etc/passwd",
        "ftp://example.com/file",
        "http://internal-service.local/",
    ]
    for url in blocked_urls:
        ok, reason = validate_url_safe(url)
        assert not ok, f"Expected SSRF guard to block {url}"
        assert reason


def test_ssrf_allows_public_ip_resolution(monkeypatch):
    def fake_getaddrinfo(host, port, *args, **kwargs):
        return [(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("93.184.216.34", port))]

    monkeypatch.setattr(socket, "getaddrinfo", fake_getaddrinfo)
    ok, reason = validate_url_safe("https://www.chevening.org/apply/")
    assert ok, f"Expected public URL to be allowed, got: {reason}"


def test_independent_source_gate_excludes_poster_and_social():
    poster_domain = "global-edu-fasttrack-2026.xyz"
    assert not is_independent_source("https://global-edu-fasttrack-2026.xyz/apply", poster_domain)
    assert not is_independent_source("https://sub.global-edu-fasttrack-2026.xyz/", poster_domain)
    assert not is_independent_source("https://facebook.com/fasttrack", poster_domain)
    assert not is_independent_source("https://line.me/ti/p/@fasttrack", poster_domain, "@fasttrack")
    assert not is_independent_source("https://scholarship.in.th/chevening/", "scholarship.in.th")
    assert is_independent_source("https://www.chevening.org/apply/", "scholarship.in.th")


def test_poster_and_source_classification():
    assert classify_poster("chevening.org") == "official_provider"
    assert classify_poster("ocsc.go.th") == "official_provider"
    assert classify_poster("scholarship.in.th") == "known_agency_or_aggregator"
    assert classify_poster("global-edu-fasttrack-2026.xyz") == "unknown_account_or_site"

    assert classify_source_type("https://www.chevening.org/apply/") == "government"
    assert classify_source_type("https://www.chula.ac.th/scholarships") == "university"
    assert classify_source_type("https://www.bangkokpost.com/thailand/general") == "news"
    assert classify_source_type("https://random-scam-blog.xyz/post") is None


def test_bilingual_extraction_demo1_and_demo2():
    demo1 = DEMOS[0]
    demo2 = DEMOS[1]

    async def _run():
        # Demo 1 EN
        ext1_en = await extract_scholarship_info(demo1["content_en"])
        assert ext1_en.detected_lang == "en"
        assert ext1_en.poster_domain == "global-edu-fasttrack-2026.xyz"
        assert set(ext1_en.observation_flags) >= {"upfront_fee", "guaranteed_award", "private_chat", "sensitive_id"}

        # Demo 1 TH
        ext1_th = await extract_scholarship_info(demo1["content_th"])
        assert ext1_th.detected_lang == "th"
        assert set(ext1_th.observation_flags) >= {"upfront_fee", "guaranteed_award", "private_chat", "sensitive_id"}

        # Demo 2 EN & TH (must NOT flag upfront_fee)
        ext2_en = await extract_scholarship_info(demo2["content_en"])
        assert ext2_en.detected_lang == "en"
        assert ext2_en.poster_domain == "scholarship.in.th"
        assert "upfront_fee" not in ext2_en.observation_flags

        ext2_th = await extract_scholarship_info(demo2["content_th"])
        assert ext2_th.detected_lang == "th"
        assert ext2_th.poster_domain == "scholarship.in.th"
        assert "upfront_fee" not in ext2_th.observation_flags

    asyncio.run(_run())


def test_api_endpoints_and_neutral_wording():
    client = TestClient(app)

    assert client.get("/health").status_code == 200
    demos_resp = client.get("/api/demos")
    assert demos_resp.status_code == 200
    demos_list = demos_resp.json()["demos"]
    assert len(demos_list) >= 6
    assert demos_list[2]["input_type"] == "url"
    assert demos_list[3]["input_type"] == "url"
    assert demos_list[4]["id"] == "demo_5"

    forbidden_verdict_terms = ("scam", "fraud", "safe", "legit", "partial", "risk score", "%")

    # Demo 1 (Suspicious post) with mocked offline search/RDAP
    with (
        patch("app.pipeline.searcher._ddgs_search_sync", return_value=[]),
        patch("app.pipeline.poster.lookup_rdap_age", new=AsyncMock(return_value="No RDAP registration record found")),
    ):
        resp1 = client.post(
            "/api/check",
            json={"input_type": "text", "content": DEMOS[0]["content_en"], "lang": "en"},
        )
        assert resp1.status_code == 200
        data1 = resp1.json()
        assert data1["header"]["independent_sources_count"] == 0
        assert data1["header"]["coverage_text"] == "0 independent sources found"
        assert data1["header"]["overall_status"] == "warning_signs"
        assert data1["section_b"]["found"] is False
        assert "No official page found" in data1["section_b"]["note"]
        assert data1["section_e"]["aoc_1441"]["hotline"] == "1441"

        text_to_audit = " ".join(
            [data1["header"]["coverage_text"], data1["section_b"]["note"]]
            + data1["section_d"]
        ).lower()
        for term in forbidden_verdict_terms:
            # Allow "100%" only inside the quoted example ('100% guaranteed') in observation text
            if term == "%":
                cleaned = text_to_audit.replace("100% guaranteed", "")
                assert "%" not in cleaned, f"Unexpected percentage in report: {cleaned}"
            else:
                assert not re.search(rf"\b{re.escape(term)}\b", text_to_audit), (
                    f"Forbidden verdict term '{term}' found in: {text_to_audit}"
                )

    # Demo 2 (Real third-party post) with mocked search/fetch/RDAP
    fake_chevening_fetch = FetchResult(
        success=True,
        raw_text=(
            "Chevening Scholarships\n"
            "Amount: Full university tuition fees and monthly living stipend\n"
            "Eligibility: Undergraduate degree and 2 years work experience\n"
            "Fees: Free to apply (no application fee)\n"
            "Deadline: November 2026\n"
        ),
        page_title="Chevening Scholarships | Official Site",
        domain="chevening.org",
        final_url="https://www.chevening.org/apply/",
    )
    with (
        patch(
            "app.pipeline.searcher._ddgs_search_sync",
            return_value=[
                {
                    "title": "Chevening Scholarships — UK Government",
                    "href": "https://www.chevening.org/apply/",
                    "body": "Official Chevening scholarship portal.",
                },
                {
                    "title": "British Council Thailand — Chevening",
                    "href": "https://www.britishcouncil.or.th/en/study-uk/scholarships/chevening",
                    "body": "Information on Chevening awards in Thailand.",
                },
            ],
        ),
        patch("app.pipeline.searcher.fetch_url", new=AsyncMock(return_value=fake_chevening_fetch)),
        patch("app.pipeline.poster.lookup_rdap_age", new=AsyncMock(return_value="Registered 2002-05-01 (~24y ago)")),
    ):
        resp2 = client.post(
            "/api/check",
            json={"input_type": "text", "content": DEMOS[1]["content_th"], "lang": "th"},
        )
        assert resp2.status_code == 200
        data2 = resp2.json()
        assert data2["report_lang"] == "th"
        assert data2["header"]["independent_sources_count"] >= 2
        # The official source and apply channel are independently confirmed. Detail
        # comparisons still surface as review items because the page is in English.
        assert data2["header"]["overall_status"] == "evidence_found"
        assert "พบแหล่งข้อมูลอิสระ" in data2["header"]["coverage_text"]
        assert data2["section_b"]["found"] is True
        assert len(data2["section_b"]["comparison_rows"]) == 4
        assert {row["status"] for row in data2["section_b"]["comparison_rows"]} == {"needs_review"}
        assert len(data2["section_c"]) >= 2
        assert data2["section_a"]["poster_type"] == "known_agency_or_aggregator"

    # Unsure state: unverified post with no official match and no high-risk flags
    with (
        patch("app.pipeline.searcher._ddgs_search_sync", return_value=[]),
        patch("app.pipeline.poster.lookup_rdap_age", new=AsyncMock(return_value="Domain age unavailable")),
    ):
        resp_unsure = client.post(
            "/api/check",
            json={
                "input_type": "text",
                "content": "ABC Overseas Study Grant 2026\nPosted by: Local Student Club\nDeadline: June 2026",
                "lang": "en",
            },
        )
        assert resp_unsure.status_code == 200
        assert resp_unsure.json()["header"]["overall_status"] == "not_enough_evidence"

    # Demo 5 (Thai OCSC listing) extraction check
    ext5 = asyncio.run(extract_scholarship_info(DEMOS[4]["content_th"]))
    assert ext5.detected_lang == "th"
    assert ext5.poster_domain == "dek-d.com"
    assert "upfront_fee" not in ext5.observation_flags
