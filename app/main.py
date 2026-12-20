from __future__ import annotations

import base64
import asyncio
import io
import json
import os
import sqlite3
from pathlib import Path
from typing import Literal
from urllib.parse import urlparse
from uuid import uuid4

import httpx
from dotenv import load_dotenv
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles
from PIL import Image

from app.models import CheckRequest, EvidenceReport, FetchResult
from app.pipeline import demo_cache
from app.pipeline.extractor import extract_scholarship_info
from app.pipeline.fetcher import extract_domain, extract_text_from_image, fetch_url, validate_url_safe
from app.pipeline.poster import identify_poster
from app.pipeline.report import build_report
from app.pipeline.searcher import is_verified_source, search_independent_sources

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent
STATIC_DIR = BASE_DIR / "static"
DEMOS_PATH = Path(__file__).resolve().parent / "data" / "demo_posts.json"
SUBMISSIONS_DB_PATH = Path(os.getenv("SUBMISSIONS_DB_PATH", str(Path(__file__).resolve().parent / "data" / "submissions.sqlite3")))
MAX_EVIDENCE_FILES = 4
MAX_EVIDENCE_BYTES = 5 * 1024 * 1024
MAX_SOURCE_IMAGE_BYTES = 3 * 1024 * 1024
ALLOWED_EVIDENCE_TYPES = {"image/png", "image/jpeg", "image/webp"}
ALLOWED_SOURCE_IMAGE_TYPES = {"image/png", "image/jpeg", "image/webp"}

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


@app.get("/report")
async def report_page() -> FileResponse:
    return FileResponse(STATIC_DIR / "report.html")


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/source-image")
async def get_official_source_image(image_url: str, source_url: str) -> Response:
    """Proxy a small image only from the same curated domain as a verified source page."""
    if demo_cache.is_demo_mode():
        raise HTTPException(status_code=404, detail="Source images are unavailable in offline demo mode.")
    source_domain = extract_domain(source_url)
    image_domain = extract_domain(image_url)
    if not source_domain or not is_verified_source(source_url) or image_domain != source_domain:
        raise HTTPException(status_code=404, detail="No verified source image is available.")

    is_safe, _ = await asyncio.to_thread(validate_url_safe, image_url)
    if not is_safe:
        raise HTTPException(status_code=404, detail="No verified source image is available.")

    try:
        async with httpx.AsyncClient(timeout=8.0, follow_redirects=False) as client:
            async with client.stream("GET", image_url, headers={"User-Agent": "StudySafe/0.1"}) as upstream:
                if upstream.status_code != 200:
                    raise HTTPException(status_code=404, detail="Source image is unavailable.")
                media_type = upstream.headers.get("content-type", "").split(";", 1)[0].lower()
                if media_type not in ALLOWED_SOURCE_IMAGE_TYPES:
                    raise HTTPException(status_code=415, detail="Source did not provide a supported image.")
                content_length = upstream.headers.get("content-length")
                if content_length and int(content_length) > MAX_SOURCE_IMAGE_BYTES:
                    raise HTTPException(status_code=413, detail="Source image is too large.")
                chunks: list[bytes] = []
                total = 0
                async for chunk in upstream.aiter_bytes():
                    total += len(chunk)
                    if total > MAX_SOURCE_IMAGE_BYTES:
                        raise HTTPException(status_code=413, detail="Source image is too large.")
                    chunks.append(chunk)
    except HTTPException:
        raise
    except (httpx.HTTPError, ValueError) as exc:
        raise HTTPException(status_code=502, detail="Could not load the source image.") from exc

    image_bytes = b"".join(chunks)
    try:
        with Image.open(io.BytesIO(image_bytes)) as image:
            if image.width * image.height > 25_000_000:
                raise HTTPException(status_code=413, detail="Source image dimensions are too large.")
            image.verify()
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=415, detail="Source image is invalid.") from exc

    return Response(
        content=image_bytes,
        media_type=media_type,
        headers={"Cache-Control": "public, max-age=3600", "X-Content-Type-Options": "nosniff"},
    )


@app.get("/api/demos")
async def get_demos() -> dict:
    with DEMOS_PATH.open("r", encoding="utf-8") as fh:
        return json.load(fh)


@app.get("/api/config")
async def get_config() -> dict:
    """Lets the page show the demo-mode banner, so nobody mistakes saved results for live ones."""
    return {"demo_mode": demo_cache.is_demo_mode()}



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


def _submission_db() -> sqlite3.Connection:
    SUBMISSIONS_DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(SUBMISSIONS_DB_PATH)
    connection.execute("PRAGMA foreign_keys = ON")
    connection.execute(
        """CREATE TABLE IF NOT EXISTS submissions (
            id TEXT PRIMARY KEY,
            submission_type TEXT NOT NULL CHECK (submission_type IN ('public', 'agency')),
            scholarship_name TEXT NOT NULL,
            source_url TEXT,
            organization_name TEXT,
            contact_email TEXT,
            message TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'pending_review' CHECK (status = 'pending_review'),
            created_at TEXT NOT NULL
        )"""
    )
    connection.execute(
        """CREATE TABLE IF NOT EXISTS submission_evidence (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            submission_id TEXT NOT NULL REFERENCES submissions(id) ON DELETE CASCADE,
            filename TEXT NOT NULL,
            content_type TEXT NOT NULL,
            content BLOB NOT NULL
        )"""
    )
    return connection


@app.post("/api/submissions")
async def submit_report_evidence(
    submission_type: Literal["public", "agency"] = Form(...),
    scholarship_name: str = Form(...),
    message: str = Form(...),
    source_url: str = Form(""),
    organization_name: str = Form(""),
    contact_email: str = Form(""),
    evidence: list[UploadFile] | None = File(default=None),
) -> dict[str, str]:
    scholarship_name = scholarship_name.strip()
    message = message.strip()
    source_url = source_url.strip()
    organization_name = organization_name.strip()
    contact_email = contact_email.strip()
    if not scholarship_name or len(scholarship_name) > 180:
        raise HTTPException(status_code=400, detail="Scholarship name is required and must be at most 180 characters.")
    if len(message) < 10 or len(message) > 5000:
        raise HTTPException(status_code=400, detail="Please provide 10 to 5000 characters describing the evidence.")
    if len(organization_name) > 200 or len(contact_email) > 200:
        raise HTTPException(status_code=400, detail="Organization name and contact email must be at most 200 characters.")
    if submission_type == "agency" and not organization_name:
        raise HTTPException(status_code=400, detail="Agency submissions must include an organization name.")
    if source_url:
        parsed = urlparse(source_url)
        if parsed.scheme not in ("http", "https") or not parsed.hostname:
            raise HTTPException(status_code=400, detail="Source URL must be an http or https link.")

    files = evidence or []
    if len(files) > MAX_EVIDENCE_FILES:
        raise HTTPException(status_code=400, detail=f"Attach at most {MAX_EVIDENCE_FILES} images.")
    stored_files: list[tuple[str, str, bytes]] = []
    for upload in files:
        content_type = (upload.content_type or "").lower()
        if content_type not in ALLOWED_EVIDENCE_TYPES:
            raise HTTPException(status_code=400, detail="Evidence must be a PNG, JPG, or WEBP image.")
        data = await upload.read(MAX_EVIDENCE_BYTES + 1)
        if not data or len(data) > MAX_EVIDENCE_BYTES:
            raise HTTPException(status_code=400, detail="Each evidence image must be between 1 byte and 5 MB.")
        try:
            with Image.open(io.BytesIO(data)) as image:
                if image.width * image.height > 25_000_000:
                    raise HTTPException(status_code=400, detail="Evidence images must be 25 megapixels or smaller.")
                image.verify()
        except HTTPException:
            raise
        except Exception as exc:
            raise HTTPException(status_code=400, detail="An attached file is not a valid image.") from exc
        stored_files.append((Path(upload.filename or "evidence-image").name[:200], content_type, data))

    submission_id = uuid4().hex
    try:
        connection = _submission_db()
        try:
            with connection:
                connection.execute(
                    "INSERT INTO submissions (id, submission_type, scholarship_name, source_url, organization_name, contact_email, message, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, datetime('now'))",
                    (submission_id, submission_type, scholarship_name, source_url or None, organization_name or None, contact_email or None, message),
                )
                connection.executemany(
                    "INSERT INTO submission_evidence (submission_id, filename, content_type, content) VALUES (?, ?, ?, ?)",
                    [(submission_id, filename, content_type, data) for filename, content_type, data in stored_files],
                )
        finally:
            connection.close()
    except sqlite3.Error as exc:
        raise HTTPException(status_code=503, detail="Could not save the submission. Please try again later.") from exc

    return {
        "id": submission_id,
        "status": "pending_review",
        "message": "Submission received and pending review. It does not automatically verify a source.",
    }
