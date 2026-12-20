"""WP1: the checker must not report evidence for a post just because it uses a real scholarship name."""
from __future__ import annotations

import json
import re
from pathlib import Path
from unittest.mock import AsyncMock, patch

from fastapi.testclient import TestClient

from app.main import app
from app.models import FetchResult
from app.pipeline.extractor import detect_observation_flags

DEMOS = json.loads(
    (Path(__file__).resolve().parent.parent / "app" / "data" / "demo_posts.json").read_text(encoding="utf-8")
)["demos"]

CHEVENING_RESULTS = [
    {
        "title": "Chevening Scholarships — UK Government",
        "href": "https://www.chevening.org/apply/",
        "body": "Official Chevening scholarship portal.",
    }
]
CHEVENING_FETCH = FetchResult(
    success=True,
    raw_text="Chevening Scholarships\nFees: Free to apply (no application fee)\nDeadline: November 2026\n",
    page_title="Chevening Scholarships | Official Site",
    domain="chevening.org",
    final_url="https://www.chevening.org/apply/",
    page_image_url="https://www.chevening.org/media/scholars.webp",
    page_image_alt="Chevening scholars",
    page_links=[{"url": "https://www.chevening.org/apply/", "label": "Apply now"}],
)


def _check(content: str, search_results: list[dict], lang: str = "en") -> dict:
    client = TestClient(app)
    with (
        patch("app.pipeline.searcher._ddgs_search_sync", return_value=search_results),
        patch("app.pipeline.searcher.fetch_url", new=AsyncMock(return_value=CHEVENING_FETCH)),
        patch("app.pipeline.poster.lookup_rdap_age", new=AsyncMock(return_value="Registered 2026-11-01")),
    ):
        resp = client.post("/api/check", json={"input_type": "text", "content": content, "lang": lang})
    assert resp.status_code == 200, resp.text
    return resp.json()


def test_chevening_name_with_lookalike_apply_link_is_not_evidence_found():
    post = (
        "Chevening Scholarships 2026 — fully funded study in the UK\n"
        "Provider: Chevening\n"
        "Deadline: 5 November 2026\n"
        "How to apply: fill in the form at https://chevening-apply.com/register"
    )
    data = _check(post, CHEVENING_RESULTS)
    assert data["section_b"]["found"] is True  # the scholarship is real...
    assert data["section_b"]["apply_channel_matches"] is False  # ...but the apply link is not official
    assert "apply_link_mismatch" in data["extraction_summary"]["observation_flags"]
    assert data["header"]["overall_status"] != "evidence_found"
    assert any("chevening-apply.com" in obs for obs in data["section_d"])


def test_official_link_pasted_in_post_is_not_counted_as_evidence():
    post = (
        "Chevening Scholarships 2026\n"
        "Posted by: Study Abroad Club (https://studyabroad-club.example)\n"
        "More info: https://www.chevening.org\n"
        "Deadline: 5 November 2026"
    )
    data = _check(post, search_results=[])
    assert data["section_b"]["found"] is False
    assert data["header"]["independent_sources_count"] == 0
    assert data["header"]["overall_status"] != "evidence_found"


def test_free_to_apply_does_not_hide_a_deposit_demand():
    assert "upfront_fee" in detect_observation_flags("สมัครฟรี! แค่โอนค่ามัดจำ 500 บาท")
    assert "upfront_fee" in detect_observation_flags("Free to apply! Just pay a $50 deposit to hold your place.")
    # Saying there is no fee, with no amount demanded, stays clean.
    assert "upfront_fee" not in detect_observation_flags("สมัครฟรี ไม่มีค่าธรรมเนียมการสมัคร")
    assert "upfront_fee" not in detect_observation_flags("ไม่มีค่าดำเนินการล่วงหน้าให้บุคคลทั่วไป")


def test_demo2_real_aggregator_post_still_gets_evidence_found():
    data = _check(DEMOS[1]["content_en"], CHEVENING_RESULTS)
    assert data["section_b"]["verified_source"] is True
    assert data["section_b"]["url"] == "https://www.chevening.org/apply/"
    assert data["section_b"]["apply_channel_matches"] is True
    assert data["section_b"]["official_apply_url"] == "https://www.chevening.org/apply/"
    assert "application_links" not in data["section_e"]
    assert data["header"]["overall_status"] == "evidence_found"
    assert data["header"]["overall_status_label"] == "Evidence found"
    assert data["section_e"]["source_image"] == {
        "image_url": "https://www.chevening.org/media/scholars.webp",
        "source_url": "https://www.chevening.org/apply/",
        "alt": "Chevening scholars",
    }


def test_thai_labels_and_no_safe_wording_anywhere_in_output():
    for demo, results in ((DEMOS[0], []), (DEMOS[1], CHEVENING_RESULTS)):
        data = _check(demo["content_th"], results, lang="th")
        assert data["header"]["overall_status_label"] in ("พบหลักฐานรองรับ", "หลักฐานยังไม่พอ", "พบสัญญาณเสี่ยง")
        dumped = json.dumps(data, ensure_ascii=False).lower().replace("studysafe", "")
        assert not re.search(r"\bsafe\b|ปลอดภัย", dumped), "verdict wording must not say safe"


FINLAND_JOB_POST = (
    "รับสมัครงานแพ็กปลาฟินแลนด์ รายได้ 80,000 บาท/เดือน ไม่ต้องมีประสบการณ์\n"
    "ค่าวีซ่า 35,000 บาท ค่าประกัน 15,000 บาท ทักไลน์ @finjob"
)
UNRELATED_UNIVERSITY_RESULTS = [
    {
        "title": "รับสมัครนักศึกษาระดับบัณฑิตศึกษา มหาวิทยาลัยเชียงใหม่",
        "href": "https://admission.reg.cmu.ac.th/graduate/",
        "body": "ประกาศรับสมัครปริญญาโท ปีการศึกษา 2569",
    }
]


def test_unrelated_university_page_is_not_the_official_page():
    data = _check(FINLAND_JOB_POST, UNRELATED_UNIVERSITY_RESULTS, lang="th")
    assert data["section_b"]["found"] is False
    assert data["header"]["overall_status"] == "warning_signs"


def test_overseas_job_fees_and_line_contact_are_flagged():
    flags = detect_observation_flags(FINLAND_JOB_POST)
    assert "upfront_fee" in flags
    assert "private_chat" in flags
    assert "upfront_fee" in detect_observation_flags("งานฟาร์มออสเตรเลีย จ่ายค่านายหน้า 150,000 บาท")
    assert "guaranteed_award" in detect_observation_flags("ได้วีซ่าแน่นอน")
