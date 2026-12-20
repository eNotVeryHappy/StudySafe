"""WP3: parent mode (scam type B, fake police + "your child won a scholarship")."""
from __future__ import annotations

import json
import re
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from app.main import app
from app.pipeline.parent import extract_story_facts, score_parent_check

DEMOS = json.loads(
    (Path(__file__).resolve().parent.parent / "app" / "data" / "demo_posts.json").read_text(encoding="utf-8")
)["demos"]


def _post(story: str, answers: dict, lang: str = "th") -> dict:
    client = TestClient(app)
    with patch("app.pipeline.searcher._ddgs_search_sync", return_value=[]):
        resp = client.post("/api/parent-check", json={"story": story, "answers": answers, "lang": lang})
    assert resp.status_code == 200, resp.text
    return resp.json()


def test_two_high_weight_yes_answers_mean_stop_transfer():
    data = _post("ลูกโทรมาบอกว่ามีปัญหาเรื่องเอกสารเรียนต่อ", {"police_claim": "yes", "secrecy": "yes"})
    assert data["outcome"] == "stop_transfer"
    assert data["outcome_label"] == "หยุดโอนทันที"
    assert any(h["tel"] == "tel:1441" for h in data["hotlines"])


def test_scholarship_plus_statement_story_is_stop_transfer_without_answers():
    data = _post("ลูกบอกได้ทุนญี่ปุ่น ต้องโชว์ statement 3 แสนบาทให้สถานทูตดู", {})
    assert data["outcome"] == "stop_transfer"
    assert "show_statement" in data["facts"]["requested_actions"]


def test_one_yes_answer_is_warning_signs():
    data = _post("ลูกบอกว่ามีคนโทรมาเรื่องเรียนต่อ", {"urgent_today": "yes"}, lang="th")
    assert data["outcome"] == "warning_signs"


def test_no_safe_outcome_even_with_no_answers_and_official_source():
    facts, _ = extract_story_facts("My child got the Chevening scholarship interview next month.", "en")
    outcome, _ = score_parent_check(facts, {c: "no" for c in ("police_claim", "secrecy")}, official_found=True, lang="en")
    assert outcome == "not_enough_evidence"


def test_parent_output_never_says_safe():
    for lang in ("th", "en"):
        demo = DEMOS[5]
        data = _post(demo[f"content_{lang}"], demo["answers"], lang=lang)
        assert data["outcome"] == "stop_transfer"
        dumped = json.dumps(data, ensure_ascii=False).lower()
        assert not re.search(r"\bsafe\b|ปลอดภัย", dumped)


def test_amount_and_actions_extracted_from_thai_story():
    facts, _ = extract_story_facts("ลูกบอกได้ทุนญี่ปุ่น ต้องโอน 3 แสนเข้าบัญชีค้ำประกัน", "th")
    assert facts.mentions_scholarship
    assert facts.amount.startswith("3 แสน")
    assert "guarantee_account" in facts.requested_actions
