from __future__ import annotations

import base64
import json
from pathlib import Path
from typing import Literal

from dotenv import load_dotenv
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.models import CheckRequest, EvidenceReport, FetchResult, ParentCheckRequest, ParentReport
from app.pipeline import demo_cache, parent
from app.pipeline.extractor import extract_scholarship_info
from app.pipeline.fetcher import extract_text_from_image, fetch_url
from app.pipeline.poster import identify_poster
from app.pipeline.report import build_report
from app.pipeline.searcher import search_independent_sources

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent
STATIC_DIR = BASE_DIR / "static"
DEMOS_PATH = Path(__file__).resolve().parent / "data" / "demo_posts.json"

app = FastAPI(
    title="StudySafe",
    description="StudySafe — Bilingual (TH/EN) research assistant for verifying scholarship posts.",
    version="0.1.0",
)

app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


async def run_pipeline(
    raw_text: str,
    fetch_result: FetchResult | None,
    input_checked: str,
    lang_pref: Literal["auto", "th", "en"] = "auto",
) -> EvidenceReport:
    extracted = await extract_scholarship_info(raw_text, fetch_result=fetch_result)
    report_lang: Literal["th", "en"] = (
        extracted.detected_lang if lang_pref == "auto" else lang_pref
    )
    section_a = await identify_poster(extracted, report_lang)
    section_b, section_c = await search_independent_sources(extracted, report_lang)
    return build_report(
        extracted=extracted,
        section_a=section_a,
        section_b=section_b,
        section_c=section_c,
        input_checked=input_checked,
        lang=report_lang,
    )


@app.get("/")
async def index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/demos")
async def get_demos() -> dict:
    with DEMOS_PATH.open("r", encoding="utf-8") as fh:
        return json.load(fh)


@app.get("/api/config")
async def get_config() -> dict:
    """Lets the page show the demo-mode banner, so nobody mistakes saved results for live ones."""
    return {"demo_mode": demo_cache.is_demo_mode()}


@app.get("/api/parent-checklist")
async def get_parent_checklist(lang: Literal["th", "en"] = "th") -> dict:
    return {"lang": lang, "items": parent.checklist_for(lang)}


@app.post("/api/parent-check", response_model=ParentReport)
async def parent_check(req: ParentCheckRequest) -> ParentReport:
    story = req.story.strip()
    if not story:
        raise HTTPException(status_code=400, detail="Story cannot be empty.")
    lang = parent.resolve_lang(story, req.lang)
    facts, search_target = parent.extract_story_facts(story, lang)
    section_b, _ = await search_independent_sources(search_target, lang)
    return parent.build_parent_report(story, req.answers, facts, section_b, lang)


@app.post("/api/check", response_model=EvidenceReport)
async def check_scholarship(req: CheckRequest) -> EvidenceReport:
    content = req.content.strip()
    if not content:
        raise HTTPException(status_code=400, detail="Input content cannot be empty.")

    if req.input_type == "url":
        fetch_res = await fetch_url(content)
        if not fetch_res.success:
            raise HTTPException(
                status_code=422,
                detail={
                    "message": fetch_res.error or "Failed to fetch URL.",
                    "login_wall": fetch_res.login_wall,
                },
            )
        return await run_pipeline(
            raw_text=fetch_res.raw_text,
            fetch_result=fetch_res,
            input_checked=fetch_res.final_url or content,
            lang_pref=req.lang,
        )

    if req.input_type == "screenshot":
        # Accept base64-encoded image string (with or without data URL prefix)
        b64_part = content.split(",", 1)[-1] if "," in content else content
        try:
            image_bytes = base64.b64decode(b64_part, validate=True)
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f"Invalid base64 image data: {exc}")

        ocr_res = await extract_text_from_image(image_bytes)
        if not ocr_res.success:
            raise HTTPException(status_code=422, detail={"message": ocr_res.error})
        return await run_pipeline(
            raw_text=ocr_res.raw_text,
            fetch_result=ocr_res,
            input_checked=f"Screenshot ({ocr_res.ocr_engine or 'OCR'})",
            lang_pref=req.lang,
        )

    # Default: pasted text
    return await run_pipeline(
        raw_text=content,
        fetch_result=None,
        input_checked="Pasted post text",
        lang_pref=req.lang,
    )


@app.post("/api/check/upload", response_model=EvidenceReport)
async def check_screenshot_upload(
    file: UploadFile = File(...),
    lang: Literal["auto", "th", "en"] = Form("auto"),
) -> EvidenceReport:
    image_bytes = await file.read()
    if not image_bytes:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    mime_type = file.content_type or "image/png"
    ocr_res = await extract_text_from_image(image_bytes, mime_type=mime_type)
    if not ocr_res.success:
        raise HTTPException(status_code=422, detail={"message": ocr_res.error})

    return await run_pipeline(
        raw_text=ocr_res.raw_text,
        fetch_result=ocr_res,
        input_checked=f"Screenshot: {file.filename or 'upload'} ({ocr_res.ocr_engine or 'OCR'})",
        lang_pref=lang,
    )
