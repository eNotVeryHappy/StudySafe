"""WP2: demo mode serves saved results and never needs the network for the saved demos."""
from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from app.main import app
from app.pipeline import demo_cache

DEMOS = json.loads(
    (Path(__file__).resolve().parent.parent / "app" / "data" / "demo_posts.json").read_text(encoding="utf-8")
)["demos"]


def _boom(*_a, **_k):
    raise AssertionError("demo mode must not hit the network for a saved demo")


def test_demo_mode_replays_every_demo_without_network(monkeypatch):
    monkeypatch.setenv("STUDYSAFE_DEMO_MODE", "1")
    monkeypatch.delenv("STUDYSAFE_DEMO_RECORD", raising=False)
    demo_cache.reset()
    client = TestClient(app)
    assert client.get("/api/config").json() == {"demo_mode": True}
    with (
        patch("app.pipeline.searcher._ddgs_search_sync", side_effect=_boom),
        patch("app.pipeline.poster._rdap_registration", side_effect=_boom),
        patch("app.pipeline.fetcher._fetch_url_live", side_effect=_boom),
    ):
        for demo in DEMOS:
            for lang in ("th", "en"):
                if demo["input_type"] == "parent":
                    r = client.post("/api/parent-check", json={"story": demo[f"content_{lang}"], "answers": demo["answers"], "lang": lang})
                    assert r.json()["outcome"] == "stop_transfer"
                    continue
                content = demo.get("url") or demo[f"content_{lang}"]
                r = client.post("/api/check", json={"input_type": demo["input_type"], "content": content, "lang": lang})
                if demo["id"] == "demo_4":
                    assert r.status_code == 422  # the .xyz site does not resolve; saved as a failed fetch
                    continue
                status = r.json()["header"]["overall_status"]
                expected = {"demo_1": "warning_signs", "demo_7": "not_enough_evidence"}.get(demo["id"], "evidence_found")
                assert status == expected, (demo["id"], lang, status)
    demo_cache.reset()


def test_demo_mode_off_by_default(monkeypatch):
    monkeypatch.delenv("STUDYSAFE_DEMO_MODE", raising=False)
    assert TestClient(app).get("/api/config").json() == {"demo_mode": False}
