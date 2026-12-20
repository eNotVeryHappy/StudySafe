from __future__ import annotations

from datetime import datetime, timezone
import re
from typing import Literal
from urllib.parse import urlparse

from app.models import (
    EvidenceReport,
    ExtractedScholarship,
    OfficialSourceResult,
    PosterIdentity,
    ReportHeader,
    SectionE,
    TrackRecordItem,
)


def _build_observations(
    extracted: ExtractedScholarship,
    section_b: OfficialSourceResult,
    lang: Literal["th", "en"],
) -> list[str]:
    obs: list[str] = []
    flags = set(extracted.observation_flags)

    if "upfront_fee" in flags:
        obs.append(
            "This post mentions an upfront, processing, or registration fee. Most legitimate government and university scholarships do not charge fees to reserve a seat; confirm directly on the official provider site before paying."
            if lang == "en"
            else "โพสต์นี้มีการกล่าวถึงค่าดำเนินการ ค่ามัดจำ หรือค่าจองสิทธิ์ โดยทั่วไปทุนรัฐบาลและมหาวิทยาลัยทางการมักไม่เรียกเก็บเงินเพื่อจองสิทธิ์ ควรตรวจสอบกับเว็บไซต์ทางการของผู้ให้ทุนก่อนโอนเงิน"
        )

    if "guaranteed_award" in flags:
        obs.append(
            "This post uses guaranteed-award language (e.g., '100% guaranteed'). Legitimate scholarships normally select recipients through competitive review."
            if lang == "en"
            else "โพสต์นี้มีการใช้ถ้อยคำรับรองผล (เช่น 'การันตีได้ทุน 100%') โดยปกติทุนการศึกษาที่ถูกต้องจะมีกระบวนการคัดเลือกตามคุณสมบัติ"
        )

    if "private_chat" in flags:
        obs.append(
            "This post directs applicants to private messaging (such as LINE, WhatsApp, Telegram, or DM). Verify whether the official provider accepts applications through an official portal instead."
            if lang == "en"
            else "โพสต์นี้ให้ติดต่อสมัครผ่านแชทส่วนตัว (เช่น LINE, WhatsApp, Telegram หรือ DM) ควรตรวจสอบว่าผู้ให้ทุนทางการมีระบบรับสมัครผ่านเว็บไซต์ทางการหรือไม่"
        )

    if "sensitive_id" in flags:
        obs.append(
            "This post requests sensitive identity documents (such as a passport scan, national ID, or bank details) early in the process. Confirm the recipient's official identity before sending personal documents."
            if lang == "en"
            else "โพสต์นี้มีการขอเอกสารสำคัญส่วนตัว (เช่น สำเนาพาสปอร์ต บัตรประชาชน หรือข้อมูลบัญชี) ตั้งแต่ขั้นตอนแรก ควรยืนยันตัวตนผู้รับอย่างเป็นทางการก่อนส่งเอกสาร"
        )

    if not section_b.found:
        obs.append(
            "No independent official scholarship page was found matching this post's title or provider."
            if lang == "en"
            else "ไม่พบหน้าเว็บไซต์ทางการจากแหล่งข้อมูลอิสระที่ตรงกับชื่อทุนหรือผู้ให้ทุนในโพสต์นี้"
        )

    if not obs:
        obs.append(
            "No upfront fee, guaranteed-award claim, private-chat redirection, or early ID request was detected in the post text. Still verify deadlines and requirements on the official link below."
            if lang == "en"
            else "ไม่พบการเรียกเก็บค่าดำเนินการ การันตีผล 100% การชวนคุยทางแชทส่วนตัว หรือการขอเอกสารสำคัญในข้อความโพสต์ ทั้งนี้ควรตรวจสอบวันปิดรับสมัครและคุณสมบัติจากลิงก์ทางการด้านล่างอีกครั้ง"
        )

    return obs


def _determine_overall_status(
    extracted: ExtractedScholarship,
    section_a: PosterIdentity,
    section_b: OfficialSourceResult,
    independent_count: int,
    lang: Literal["th", "en"],
) -> tuple[Literal["Safe", "Unsure", "Dangerous"], str, str]:
    flags = set(extracted.observation_flags)
    rep_flagged = "flagged" in section_a.reputation_status.lower()

    if rep_flagged or len(flags) >= 2 or ("upfront_fee" in flags and not section_b.found):
        label = "Dangerous" if lang == "en" else "อันตราย (Dangerous)"
        reason = (
            "Multiple high-risk indicators detected (e.g., upfront fee, guaranteed award, private chat, or ID request) without official verification."
            if lang == "en"
            else "พบสัญญาณความเสี่ยงหลายรายการ (เช่น ค่าดำเนินการล่วงหน้า การันตีผล แชทส่วนตัว หรือขอเอกสารสำคัญ) และไม่พบการยืนยันจากแหล่งทางการ"
        )
        return "Dangerous", label, reason

    comparison_statuses = [row.status for row in section_b.comparison_rows]
    if "mismatch" in comparison_statuses:
        label = "Unsure" if lang == "en" else "ไม่แน่ใจ (Unsure)"
        reason = (
            "Some details differ between the post and the official page. Check the highlighted fields before acting."
            if lang == "en"
            else "รายละเอียดบางรายการไม่ตรงกันระหว่างโพสต์กับหน้าเว็บทางการ ควรตรวจสอบหัวข้อที่ระบุให้ชัดเจนก่อนดำเนินการ"
        )
        return "Unsure", label, reason

    missing_input = any(
        value in ("Not specified", "ไม่ระบุในโพสต์")
        for value in (extracted.name, extracted.provider, extracted.deadline, extracted.amount, extracted.eligibility, extracted.fees)
    )
    enough_comparison = bool(comparison_statuses) and all(status == "match" for status in comparison_statuses)
    if (
        ((section_b.found and enough_comparison) or (section_a.poster_type == "official_provider" and independent_count >= 1))
        and not missing_input
        and len(flags) == 0
    ):
        label = "Safe" if lang == "en" else "ปลอดภัย (Safe)"
        reason = (
            "Matched independent official source(s) with no upfront-fee, guarantee, private-chat, or early-ID indicators."
            if lang == "en"
            else "พบแหล่งข้อมูลทางการอิสระรองรับ และไม่พบสัญญาณการเรียกเก็บเงิน การันตีผล หรือการขอเอกสารสำคัญ"
        )
        return "Safe", label, reason

    label = "Unsure" if lang == "en" else "ไม่แน่ใจ (Unsure)"
    reason = (
        "Insufficient independent official confirmation or mixed signals; verify directly on the provider's official website."
        if lang == "en"
        else "ข้อมูลจากแหล่งอิสระยังไม่เพียงพอหรือไม่ชัดเจน ควรตรวจสอบกับเว็บไซต์ทางการของผู้ให้ทุนโดยตรง"
    )
    return "Unsure", label, reason


def _missing_fields(extracted: ExtractedScholarship, lang: Literal["th", "en"]) -> list[str]:
    fields = (
        ("Scholarship name", extracted.name),
        ("Provider", extracted.provider),
        ("Deadline", extracted.deadline),
        ("Amount", extracted.amount),
        ("Eligibility", extracted.eligibility),
        ("Fees", extracted.fees),
    ) if lang == "en" else (
        ("ชื่อทุน", extracted.name),
        ("ผู้ให้ทุน", extracted.provider),
        ("วันหมดเขต", extracted.deadline),
        ("มูลค่าทุน", extracted.amount),
        ("คุณสมบัติ", extracted.eligibility),
        ("ค่าธรรมเนียม", extracted.fees),
    )
    return [label for label, value in fields if value in ("Not specified", "ไม่ระบุในโพสต์")]


def build_report(
    extracted: ExtractedScholarship,
    section_a: PosterIdentity,
    section_b: OfficialSourceResult,
    section_c: list[TrackRecordItem],
    input_checked: str,
    lang: Literal["th", "en"],
) -> EvidenceReport:
    # Count unique independent source URLs
    unique_urls: set[str] = {item.url for item in section_c}
    if section_b.found and section_b.url:
        unique_urls.add(section_b.url)
    count = len(unique_urls)

    coverage_text = (
        f"{count} independent sources found"
        if lang == "en"
        else f"พบแหล่งข้อมูลอิสระ {count} แหล่ง"
    )

    overall_status, overall_label, overall_reason = _determine_overall_status(
        extracted=extracted,
        section_a=section_a,
        section_b=section_b,
        independent_count=count,
        lang=lang,
    )

    header = ReportHeader(
        scholarship_name=extracted.name,
        poster_display=f"{section_a.name} ({section_a.domain_or_account})",
        input_checked=input_checked,
        date_checked=datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        independent_sources_count=count,
        coverage_text=coverage_text,
        source_confidence=section_b.confidence_score,
        source_confidence_reason=section_b.confidence_reason,
        missing_fields=_missing_fields(extracted, lang),
        overall_status=overall_status,
        overall_status_label=overall_label,
        overall_status_reason=overall_reason,
    )

    section_d = _build_observations(extracted, section_b, lang)
    for row in section_b.comparison_rows:
        if row.status == "mismatch":
            section_d.append(
                f"{row.field}: the post and official page differ. Confirm this detail directly."
                if lang == "en"
                else f"{row.field}: ข้อมูลในโพสต์และหน้าเว็บทางการไม่ตรงกัน โปรดยืนยันรายละเอียดนี้โดยตรง"
            )
    if header.missing_fields:
        section_d.append(
            "More information is needed from the post: " + ", ".join(header.missing_fields) + "."
            if lang == "en"
            else "ข้อมูลจากโพสต์ที่ยังต้องการ: " + ", ".join(header.missing_fields) + ""
        )

    # Section E official links
    official_links: list[dict[str, str]] = []
    seen_e: set[str] = set()
    if section_b.found and section_b.url:
        official_links.append(
            {
                "label": section_b.title or ("Official Scholarship Page" if lang == "en" else "หน้าเว็บไซต์ทางการของทุน"),
                "url": section_b.url,
                "source_type": section_b.source_type or "official_site",
            }
        )
        seen_e.add(section_b.url)

    for item in section_c:
        if item.url not in seen_e and item.source_type in ("official_site", "government", "university", "foundation"):
            official_links.append(
                {
                    "label": item.title,
                    "url": item.url,
                    "source_type": item.source_type,
                }
            )
            seen_e.add(item.url)

    # These URLs come from the untrusted post. Keep them separate from official
    # sources and label them clearly so users can verify before applying.
    application_links: list[dict[str, str]] = []
    application_candidates = re.findall(r"https://[^\s<>\]\[\)\}\"']+", extracted.how_to_apply or "")
    seen_applications: set[str] = set()
    for url in application_candidates:
        url = url.rstrip(".,;:")
        parsed = urlparse(url)
        if parsed.scheme == "https" and parsed.netloc and url not in seen_applications:
            application_links.append({
                "label": "Application link from the post" if lang == "en" else "ลิงก์สมัครที่ระบุในโพสต์",
                "url": url,
            })
            seen_applications.add(url)

    aoc_1441 = (
        {
            "title": "Thailand Anti-Online Scam Operation Center (AOC 1441)",
            "hotline": "1441",
            "message": "If you have already transferred money or shared your passport/national ID, contact AOC 1441 (24/7) immediately to freeze accounts and file a report.",
        }
        if lang == "en"
        else {
            "title": "ศูนย์ปฏิบัติการแก้ไขปัญหาอาชญากรรมออนไลน์ (AOC 1441)",
            "hotline": "1441",
            "message": "หากคุณได้โอนเงิน หรือส่งสำเนาพาสปอร์ต/บัตรประชาชนไปแล้ว โปรดติดต่อสายด่วน AOC 1441 (ตลอด 24 ชั่วโมง) ทันทีเพื่อขอคำแนะนำและระงับบัญชี",
        }
    )

    guidance = (
        [
            "Search the scholarship name directly on the official university, embassy, or government website.",
            "Compare application fees, deadlines, and required documents with the official page before submitting personal data.",
        ]
        if lang == "en"
        else [
            "ค้นหาชื่อทุนโดยตรงผ่านเว็บไซต์ทางการของมหาวิทยาลัย สถานทูต หรือหน่วยงานรัฐบาล",
            "เปรียบเทียบค่าสมัคร วันหมดเขต และเอกสารที่ต้องใช้กับหน้าเว็บไซต์ทางการก่อนส่งข้อมูลส่วนตัว",
        ]
    )

    footer = (
        "Disclaimer: This report summarizes publicly observable information and independent search results. It is a research aid, not a legal, financial, or safety verdict."
        if lang == "en"
        else "ข้อจำกัดความรับผิดชอบ: รายงานนี้สรุปข้อมูลที่สังเกตได้จากโพสต์และผลการค้นหาจากแหล่งข้อมูลอิสระ เพื่อช่วยประกอบการตัดสินใจเท่านั้น ไม่ใช่คำตัดสินทางกฎหมาย การเงิน หรือการรับรองความปลอดภัย"
    )

    return EvidenceReport(
        report_lang=lang,
        header=header,
        section_a=section_a,
        section_b=section_b,
        section_c=section_c,
        section_d=section_d,
        section_e=SectionE(
            official_links=official_links[:5],
            application_links=application_links[:5],
            aoc_1441=aoc_1441,
            guidance=guidance,
        ),
        footer_disclaimer=footer,
        extraction_summary=extracted,
    )
