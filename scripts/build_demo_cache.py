"""Save real search, RDAP and page-fetch results for every demo, so the demo works offline.

Run this while the network is up, the day before or the morning of the pitch:

    uv run python scripts/build_demo_cache.py

Then start the app with STUDYSAFE_DEMO_MODE=1. The page shows a "demo mode" banner so the
judges know the results were saved earlier, not made up.
"""
from __future__ import annotations

import asyncio
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

os.environ["STUDYSAFE_DEMO_RECORD"] = "1"
os.environ.setdefault("STUDYSAFE_DEMO_MODE", "1")

from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402
from app.pipeline import demo_cache  # noqa: E402


def main() -> int:
    demo_cache.reset()
    demos = json.loads((ROOT / "app" / "data" / "demo_posts.json").read_text(encoding="utf-8"))["demos"]
    client = TestClient(app)
    for demo in demos:
        for lang in ("th", "en"):
            if demo["input_type"] == "parent":
                resp = client.post(
                    "/api/parent-check",
                    json={"story": demo[f"content_{lang}"], "answers": demo.get("answers", {}), "lang": lang},
                )
                outcome = resp.json().get("outcome") if resp.status_code == 200 else resp.text[:80]
            elif demo["input_type"] == "url":
                resp = client.post("/api/check", json={"input_type": "url", "content": demo["url"], "lang": lang})
                outcome = resp.json()["header"]["overall_status"] if resp.status_code == 200 else f"HTTP {resp.status_code}"
            else:
                resp = client.post(
                    "/api/check", json={"input_type": "text", "content": demo[f"content_{lang}"], "lang": lang}
                )
                outcome = resp.json()["header"]["overall_status"] if resp.status_code == 200 else f"HTTP {resp.status_code}"
            print(f"{demo['id']:8} {lang}  {outcome}")
    path = demo_cache.save()
    data = json.loads(path.read_text(encoding="utf-8"))
    print(f"saved {path.relative_to(ROOT)}: " + ", ".join(f"{k}={len(v)}" for k, v in data.items()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
