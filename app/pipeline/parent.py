"""Parent mode: check the "my child won a scholarship, we must transfer money" story (scam type B).

Rules decide the outcome. Nothing here calls an LLM, so the same story and answers always give the
same result and the judges can read every rule. There is no "all clear" outcome: what the child
says may have been scripted by the caller.
"""
from __future__ import annotations

import re
from datetime import datetime, timedelta, timezone
from typing import Literal

from app.models import (
    ExtractedScholarship,
    OfficialSourceResult,
    ParentAnswer,
    ParentChecklistItem,
    ParentOutcome,
    ParentReport,
    ParentStoryFacts,
)
from app.pipeline.extractor import _rule_based_extract, detect_language

Lang = Literal["th", "en"]

# Taken from real cases reported by ACSC and Khaosod English (2026).
CHECKLIST: list[dict[str, str]] = [
    {
        "id": "police_claim",
        "weight": "high",
        "th": "มีคนอ้างว่าเป็นตำรวจ, DSI, ปปง. หรือเจ้าหน้าที่ค่ายมือถือ ติดต่อลูกไหม",
        "en": "Did someone claiming to be police, DSI, AMLO or a phone company contact your child?",
    },
    {
        "id": "transfer_to_prove",
        "weight": "high",
        "th": "ถูกบอกให้โอนเงินเพื่อ \"ตรวจสอบ\" หรือ \"พิสูจน์ความบริสุทธิ์\" แล้วจะได้คืนไหม",
        "en": "Were you told to transfer money to be \"checked\" or to \"prove innocence\", and that you will get it back?",
    },
    {
        "id": "secrecy",
        "weight": "high",
        "th": "ลูกถูกห้ามบอกครอบครัวหรือใครเลยไหม",
        "en": "Was your child told not to tell family or anyone else?",
    },
    {
        "id": "always_on_call",
        "weight": "high",
        "th": "ลูกต้องวิดีโอคอลหรือเปิดสายค้างไว้ตลอดไหม",
        "en": "Does your child have to stay on a video call or keep the line open all the time?",
    },
    {
        "id": "isolated",
        "weight": "high",
        "th": "ลูกถูกสั่งให้ไปอยู่คนเดียว เช่น ที่โรงแรม หรือหายไปไม่ติดต่อไหม",
        "en": "Was your child told to stay alone, for example in a hotel, or stopped answering?",
    },
    {
        "id": "urgent_today",
        "weight": "medium",
        "th": "ถูกเร่งให้โอนภายในวันนี้ หรือโอนหลายครั้งในวันเดียวไหม",
        "en": "Are you being rushed to transfer today, or several times in one day?",
    },
]
CHECKLIST_IDS = {item["id"] for item in CHECKLIST}

ACTION_PATTERNS: dict[str, re.Pattern[str]] = {
    "show_statement": re.compile(
        r"statement|สเตท?เม้?นท์|โชว์เงิน|โชว์ยอด|แสดงเงิน|แสดงยอดเงิน|proof of funds|show (?:the )?(?:money|funds|balance)",
        re.IGNORECASE,
    ),
    "guarantee_account": re.compile(r"บัญชีค้ำประกัน|บัญชีพัก|guarantee account|escrow|safe-?keeping account", re.IGNORECASE),
    "aml_transfer": re.compile(
        r"ปปง|amlo|ตรวจสอบเงิน|ตรวจสอบบัญชี|พิสูจน์ความบริสุทธิ์|prove (?:your |their )?innocence|money[- ]laundering|ฟอกเงิน",
        re.IGNORECASE,
    ),
    "visa_fee": re.compile(r"ค่าวีซ่า|visa fee", re.IGNORECASE),
    "transfer_money": re.compile(r"โอน|transfer|wire|pay|จ่ายเงิน", re.IGNORECASE),
    "send_id": re.compile(r"บัตรประชาชน|พาสปอร์ต|หนังสือเดินทาง|passport|national id|id card", re.IGNORECASE),
}
MONEY_ACTIONS = ("show_statement", "guarantee_account", "aml_transfer", "visa_fee", "transfer_money")

ACTION_LABELS: dict[str, dict[str, str]] = {
    "show_statement": {"th": "ให้โชว์เงินหรือ statement", "en": "Show money or a bank statement"},
    "guarantee_account": {"th": "ให้โอนเข้า \"บัญชีค้ำประกัน\"", "en": "Transfer into a \"guarantee account\""},
    "aml_transfer": {"th": "ให้โอนเพื่อตรวจสอบหรือพิสูจน์ความบริสุทธิ์", "en": "Transfer to be checked or to prove innocence"},
    "visa_fee": {"th": "ให้จ่ายค่าวีซ่า", "en": "Pay a visa fee"},
    "transfer_money": {"th": "ให้โอนเงิน", "en": "Transfer money"},
    "send_id": {"th": "ให้ส่งบัตรประชาชนหรือพาสปอร์ต", "en": "Send ID card or passport"},
}

SCHOLARSHIP_RE = re.compile(r"ทุน|scholarship|grant", re.IGNORECASE)
AMOUNT_RE = re.compile(
    r"(\d[\d,.]*\s*(?:ล้าน|แสน|หมื่น|พัน)?\s*(?:บาท|thb|baht|million|k\b)?|(?:หนึ่ง|สอง|สาม|ห้า|สิบ)\s*(?:ล้าน|แสน))",
    re.IGNORECASE,
)
_UNIT_WORDS = re.compile(r"ล้าน|แสน|หมื่น|บาท|thb|baht|million", re.IGNORECASE)

OUTCOME_LABELS: dict[ParentOutcome, dict[str, str]] = {
    "stop_transfer": {"th": "หยุดโอนทันที", "en": "Stop. Do not transfer"},
    "warning_signs": {"th": "พบสัญญาณเสี่ยง", "en": "Warning signs found"},
    "not_enough_evidence": {"th": "ยังสรุปไม่ได้", "en": "Cannot conclude yet"},
}

NOT_SPECIFIED = {"th": "ไม่ระบุ", "en": "Not specified"}


def checklist_for(lang: Lang) -> list[dict[str, str]]:
    return [{"id": c["id"], "weight": c["weight"], "question": c[lang]} for c in CHECKLIST]


def _find_amount(story: str) -> str | None:
    for m in AMOUNT_RE.finditer(story):
        text = m.group(0).strip()
        if _UNIT_WORDS.search(text):
            return text
    return None


def extract_story_facts(story: str, lang: Lang) -> tuple[ParentStoryFacts, ExtractedScholarship]:
    """Pull the scholarship, provider, amount and what the family is asked to do out of the story."""
    base = _rule_based_extract(story)
    provider_known = base.provider not in ("Not specified", "ไม่ระบุในโพสต์") and base.provider != base.poster_name
    provider = base.provider if provider_known else NOT_SPECIFIED[lang]

    actions = [name for name, pat in ACTION_PATTERNS.items() if pat.search(story)]
    # "transfer" is implied by the more specific money actions; keep the list short for parents.
    if "transfer_money" in actions and any(a in actions for a in ("guarantee_account", "aml_transfer")):
        actions.remove("transfer_money")

    facts = ParentStoryFacts(
        scholarship_name=provider if provider_known else NOT_SPECIFIED[lang],
        provider=provider,
        amount=_find_amount(story) or NOT_SPECIFIED[lang],
        mentions_scholarship=bool(SCHOLARSHIP_RE.search(story)),
        requested_actions=actions,
        requested_action_labels=[ACTION_LABELS[a][lang] for a in actions],
    )

    # What the independent search should look for: only a recognised provider gives a useful query.
    search_target = base.model_copy(
        update={
            "name": base.provider if provider_known else "Not specified",
            "provider": base.provider if provider_known else "Not specified",
            "poster_domain": None,
            "poster_handle": None,
        }
    )
    return facts, search_target


def score_parent_check(
    facts: ParentStoryFacts,
    answers: dict[str, ParentAnswer],
    official_found: bool,
    lang: Lang,
) -> tuple[ParentOutcome, list[str]]:
    """Pure rules. Returns the outcome and the reasons that led to it."""
    yes_ids = [cid for cid, ans in answers.items() if ans == "yes" and cid in CHECKLIST_IDS]
    high_yes = [cid for cid in yes_ids if next(c for c in CHECKLIST if c["id"] == cid)["weight"] == "high"]
    money_asked = [a for a in facts.requested_actions if a in MONEY_ACTIONS]
    reasons: list[str] = []

    def q(cid: str) -> str:
        return next(c[lang] for c in CHECKLIST if c["id"] == cid)

    for cid in yes_ids:
        reasons.append(("ตอบว่าใช่: " if lang == "th" else "You answered yes: ") + q(cid))

    story_is_type_b = facts.mentions_scholarship and any(
        a in money_asked for a in ("show_statement", "guarantee_account", "aml_transfer", "transfer_money")
    )
    if story_is_type_b:
        reasons.insert(
            0,
            "เรื่องที่เล่ามีทั้ง \"ได้ทุน\" และ \"ต้องโอนเงินหรือโชว์เงิน\" ทุนจริงไม่ให้ผู้ปกครองโอนเข้าบัญชีบุคคลหรือโชว์ statement ทางโทรศัพท์"
            if lang == "th"
            else "The story combines \"won a scholarship\" with \"must transfer or show money\". Real scholarships never ask parents to pay into a personal account or show a statement over the phone.",
        )

    if len(high_yes) >= 2 or story_is_type_b:
        return "stop_transfer", reasons

    if yes_ids or not official_found or money_asked:
        if not official_found:
            reasons.append(
                "ไม่พบทุนนี้ในแหล่งข้อมูลทางการจากการค้นหาอิสระ"
                if lang == "th"
                else "Independent search did not find this scholarship on an official site."
            )
        if money_asked and not story_is_type_b:
            reasons.append(
                ("มีการขอให้: " if lang == "th" else "You are asked to: ")
                + ", ".join(ACTION_LABELS[a][lang] for a in money_asked)
            )
        return "warning_signs", reasons

    reasons.append(
        "ไม่พบสัญญาณเสี่ยงจากคำตอบ และพบทุนในแหล่งทางการ แต่ยังต้องยืนยันกับผู้ให้ทุนโดยตรงก่อนโอนเงินทุกครั้ง"
        if lang == "th"
        else "No warning signs in your answers and the scholarship is on an official site, but still confirm with the provider directly before any transfer."
    )
    return "not_enough_evidence", reasons


def _outcome_reason(outcome: ParentOutcome, lang: Lang) -> str:
    text = {
        "stop_transfer": {
            "th": "เรื่องนี้ตรงกับรูปแบบแก๊งคอลเซ็นเตอร์อ้างทุนการศึกษา อย่าโอนเงิน โทร 1441 ตอนนี้ และติดต่อลูกด้วยเบอร์หรือช่องทางอื่น",
            "en": "This matches the fake-police scholarship scam pattern. Do not transfer. Call 1441 now and reach your child on a different number or channel.",
        },
        "warning_signs": {
            "th": "มีสัญญาณที่ต้องตรวจสอบก่อน อย่าเพิ่งโอนเงิน ให้ติดต่อมหาวิทยาลัยหรือผู้ให้ทุนโดยตรงจากเว็บทางการ",
            "en": "There are signs to check first. Do not transfer yet. Contact the university or provider directly through their official website.",
        },
        "not_enough_evidence": {
            "th": "ยังสรุปไม่ได้ เรื่องที่ลูกเล่าอาจถูกสั่งมาให้พูด ให้ติดต่อผู้ให้ทุนโดยตรงก่อนโอนเงินทุกครั้ง",
            "en": "We cannot conclude. What your child says may have been scripted. Contact the provider directly before any transfer.",
        },
    }
    return text[outcome][lang]


def _next_steps(outcome: ParentOutcome, official_url: str | None, lang: Lang) -> list[str]:
    th = [
        "โทรหาลูกด้วยเบอร์อื่นหรือช่องทางอื่น (เช่น เพื่อนหรืออาจารย์ของลูก) ไม่ใช่สายที่คนอ้างเป็นเจ้าหน้าที่ให้มา",
        "ตำรวจและ ปปง. ไม่ให้ใครโอนเงินเพื่อ \"ตรวจสอบ\" และทุนจริงไม่ให้โอนเข้าบัญชีบุคคล",
        "ติดต่อมหาวิทยาลัยหรือผู้ให้ทุนโดยตรงจากเบอร์บนเว็บไซต์ทางการ"
        + (f" ({official_url})" if official_url else ""),
        "ถ้าโอนไปแล้ว โทร 1441 ทันทีเพื่อขอระงับบัญชีปลายทาง ยิ่งเร็วยิ่งมีโอกาสได้เงินคืน",
    ]
    en = [
        "Call your child on a different number or channel (a friend or teacher), not the line the caller gave you.",
        "Police and AMLO never ask anyone to transfer money to be \"checked\", and real scholarships never ask for transfers into personal accounts.",
        "Contact the university or provider directly using the phone number on their official website"
        + (f" ({official_url})." if official_url else "."),
        "If you already transferred, call 1441 right away to freeze the receiving account. The sooner, the better the chance to recover money.",
    ]
    return th if lang == "th" else en


def hotlines(lang: Lang) -> list[dict[str, str]]:
    return [
        {
            "number": "1441",
            "tel": "tel:1441",
            "label": "สายด่วนศูนย์ AOC 1441 (24 ชม.)" if lang == "th" else "AOC 1441 scam hotline (24/7)",
        },
        {
            "number": "191",
            "tel": "tel:191",
            "label": "แจ้งเหตุตำรวจ 191" if lang == "th" else "Police emergency 191",
        },
    ]


def build_parent_report(
    story: str,
    answers: dict[str, ParentAnswer],
    facts: ParentStoryFacts,
    section_b: OfficialSourceResult,
    lang: Lang,
) -> ParentReport:
    official_found = section_b.found
    outcome, reasons = score_parent_check(facts, answers, official_found, lang)
    bangkok = datetime.now(timezone.utc) + timedelta(hours=7)
    return ParentReport(
        report_lang=lang,
        outcome=outcome,
        outcome_label=OUTCOME_LABELS[outcome][lang],
        outcome_reason=_outcome_reason(outcome, lang),
        reasons=reasons,
        facts=facts,
        checklist=[
            ParentChecklistItem(id=c["id"], question=c[lang], weight=c["weight"], answer=answers.get(c["id"]))
            for c in CHECKLIST
        ],
        official_found=official_found,
        official_url=section_b.url if official_found else None,
        official_note=section_b.note,
        next_steps=_next_steps(outcome, section_b.url if official_found else None, lang),
        hotlines=hotlines(lang),
        date_checked=bangkok.strftime("%Y-%m-%d %H:%M") + (" (เวลาไทย)" if lang == "th" else " (Bangkok time)"),
        footer_disclaimer=(
            "แอปนี้ช่วยตรวจตามรูปแบบกลโกงที่พบบ่อย ไม่ได้ส่งเรื่องให้ตำรวจ ถ้าสงสัยให้โทร 1441 หรือแจ้งความที่ thaipoliceonline.com"
            if lang == "th"
            else "This app checks against common scam patterns. It does not report to the police. If in doubt, call 1441 or file at thaipoliceonline.com."
        ),
    )


def resolve_lang(story: str, pref: str) -> Lang:
    return detect_language(story) if pref == "auto" else pref  # type: ignore[return-value]
