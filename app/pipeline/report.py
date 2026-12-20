from __future__ import annotations

from datetime import datetime, timezone
import re
from typing import Literal
from urllib.parse import urlparse

from app.models import (
    EvidenceReport,
    ExtractedScholarship,
    OfficialSourceResult,
    OverallStatus,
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
            "This post asks for money upfront (a processing, deposit, visa, insurance or agency fee). Legitimate scholarships do not charge to reserve a seat, and for overseas jobs, check the agency with Thailand's Department of Employment first; confirm on the official site before paying."
            if lang == "en"
            else "โพสต์นี้เรียกเงินล่วงหน้า (เช่น ค่าดำเนินการ ค่ามัดจำ ค่าวีซ่า ค่าประกัน หรือค่านายหน้า) ทุนการศึกษาทางการไม่เก็บเงินเพื่อจองสิทธิ์ และการไปทำงานต่างประเทศควรตรวจกับกรมการจัดหางานก่อน ควรยืนยันกับเว็บไซต์ทางการก่อนโอนเงิน"
        )

    if "guaranteed_award" in flags:
        obs.append(
            "This post promises a guaranteed result (e.g., '100% guaranteed', 'visa guaranteed'). Real scholarships select through review, and no one can guarantee a visa."
            if lang == "en"
            else "โพสต์นี้ใช้คำรับรองผล (เช่น 'การันตีได้ทุน 100%' หรือ 'ได้วีซ่าแน่นอน') ทุนจริงมีการคัดเลือกตามคุณสมบัติ และไม่มีใครรับรองผลวีซ่าได้"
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

    if "apply_link_mismatch" in flags:
        apply = ", ".join(extracted.apply_domains[:3])
        official = ", ".join(section_b.official_domains[:3])
        obs.append(
            f"The post sends you to apply at {apply}, which is not the official site ({official}). Scammers often reuse a real scholarship name with a look-alike link."
            if lang == "en"
            else f"โพสต์นี้ให้ไปสมัครที่ {apply} ซึ่งไม่ใช่เว็บทางการ ({official}) มิจฉาชีพมักใช้ชื่อทุนจริงคู่กับลิงก์ที่หน้าตาคล้ายกัน"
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


STATUS_LABELS: dict[str, dict[str, str]] = {
    "evidence_found": {"en": "Evidence found", "th": "พบหลักฐานรองรับ"},
    "not_enough_evidence": {"en": "Not enough evidence", "th": "หลักฐานยังไม่พอ"},
    "warning_signs": {"en": "Warning signs found", "th": "พบสัญญาณเสี่ยง"},
}


def _determine_overall_status(
    extracted: ExtractedScholarship,
    section_a: PosterIdentity,
    section_b: OfficialSourceResult,
    independent_count: int,
    lang: Literal["th", "en"],
) -> tuple[OverallStatus, str, str]:
    flags = set(extracted.observation_flags)
    rep_flagged = "flagged" in section_a.reputation_status.lower()

    def _out(status: OverallStatus, reason_en: str, reason_th: str) -> tuple[OverallStatus, str, str]:
        return status, STATUS_LABELS[status][lang], (reason_en if lang == "en" else reason_th)

    if rep_flagged or len(flags) >= 2 or ("upfront_fee" in flags and not section_b.found):
        return _out(
            "warning_signs",
            "Several warning signs (such as an upfront fee, a guaranteed award, private chat, an early ID request, or an apply link that is not the official site) and no official confirmation.",
            "พบสัญญาณเสี่ยงหลายข้อ (เช่น เรียกค่าดำเนินการล่วงหน้า การันตีได้ทุน ให้คุยแชทส่วนตัว ขอเอกสารสำคัญ หรือลิงก์สมัครไม่ใช่เว็บทางการ) และไม่มีแหล่งทางการยืนยัน",
        )
    if "apply_link_mismatch" in flags:
        official = ", ".join(section_b.official_domains[:3]) or "-"
        return _out(
            "not_enough_evidence",
            f"This post uses a known scholarship name, but its apply link is not on the official site ({official}). Apply only through the official site.",
            f"โพสต์นี้ใช้ชื่อทุนที่มีอยู่จริง แต่ลิงก์สมัครไม่ใช่เว็บทางการ ({official}) ให้สมัครผ่านเว็บทางการเท่านั้น",
        )

    # Evidence found requires an independent official page, a matching application
    # channel when one is provided, and no detected warning signs. Detail gaps remain
    # visible in the report but do not erase the independent evidence that was found.
    if (
        section_b.found
        and section_b.apply_channel_matches is not False
        and independent_count >= 1
        and len(flags) == 0
    ):
        return _out(
            "evidence_found",
            "An independent search found the official page, the apply link (if any) is on the official site, and no warning signs were seen. Still confirm on the official site before you send documents or money.",
            "ค้นเจอหน้าทางการจากแหล่งอิสระ ลิงก์สมัคร (ถ้ามี) อยู่บนเว็บทางการ และไม่พบสัญญาณเสี่ยง แต่ยังควรยืนยันกับเว็บทางการก่อนส่งเอกสารหรือโอนเงิน",
        )

    return _out(
        "not_enough_evidence",
        "Independent sources do not confirm this post yet, or the signals are mixed. Check directly on the provider's official website.",
        "แหล่งข้อมูลอิสระยังยืนยันโพสต์นี้ไม่ได้ หรือสัญญาณยังไม่ชัด ควรตรวจสอบกับเว็บไซต์ทางการของผู้ให้ทุนโดยตรง",
    )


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

    if section_b.apply_channel_matches is False and "apply_link_mismatch" not in extracted.observation_flags:
        extracted.observation_flags.append("apply_link_mismatch")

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

    source_image = None
    if section_b.verified_source and section_b.url and section_b.page_image_url:
        source_image = {
            "image_url": section_b.page_image_url,
            "source_url": section_b.url,
            "alt": section_b.page_image_alt or section_b.title or "Image from the official scholarship page",
        }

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
        "Disclaimer: This report summarizes publicly observable information and independent search results. It is a research aid, not a legal or financial verdict and not a guarantee."
        if lang == "en"
        else "ข้อจำกัดความรับผิดชอบ: รายงานนี้สรุปข้อมูลที่สังเกตได้จากโพสต์และผลการค้นหาจากแหล่งข้อมูลอิสระ เพื่อช่วยประกอบการตัดสินใจเท่านั้น ไม่ใช่คำตัดสินทางกฎหมายหรือการเงิน และไม่ใช่การรับประกัน"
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
            source_image=source_image,
            aoc_1441=aoc_1441,
            guidance=guidance,
        ),
        footer_disclaimer=footer,
        extraction_summary=extracted,
    )
