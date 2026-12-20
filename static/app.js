(() => {
  let uiLang = "en";
  let activeTab = "text";
  const demosData = [
    {
      label_en: "Demo 1: Suspicious Post",
      label_th: "ตัวอย่างที่ 1: โพสต์น่าสงสัย",
      description_en: "Unverified fast-track scholarship post asking for an upfront processing fee and passport scan via private chat.",
      description_th: "โพสต์ทุนเร่งด่วนที่ไม่พบแหล่งอ้างอิง เรียกเก็บค่าดำเนินการล่วงหน้า และขอสำเนาพาสปอร์ตผ่านแชทส่วนตัว",
      input_type: "text",
      content_en: "URGENT! Global Future Leaders Fast-Track Scholarship 2026\nPosted by: Global Edu FastTrack (https://global-edu-fasttrack-2026.xyz)\nAmount: Full tuition + 50,000 THB/month stipend\nEligibility: Any high school or university student\nFees: 1,500 THB processing fee\nDeadline: 30 April 2026\nHow to apply: Add LINE @fasttrack_scholar2026 and send passport and national ID scans.",
      content_th: "ด่วน! ทุน Global Future Leaders Fast-Track Scholarship 2026\nผู้โพสต์: Global Edu FastTrack (https://global-edu-fasttrack-2026.xyz)\nมูลค่าทุน: ทุนเต็มจำนวน + ค่าครองชีพ 50,000 บาท/เดือน\nคุณสมบัติ: นักเรียนหรือนักศึกษาทุกระดับ\nเงื่อนไข: การันตีได้ทุนแน่นอน 100%\nหมดเขตรับสมัคร: 30 เมษายน 2569\nวิธีสมัคร: แอดไลน์ @fasttrack_scholar2026 ชำระค่าดำเนินการ 1,500 บาท และส่งสำเนาพาสปอร์ตกับบัตรประชาชน",
    },
    {
      label_en: "Demo 2: Chevening Official Details",
      label_th: "ตัวอย่างที่ 2: โพสต์แชร์ต่อจากแหล่งจริง",
      description_en: "A third-party Thai scholarship aggregator sharing the UK Government Chevening Scholarship with official .org link.",
      description_th: "เพจรวมข่าวทุนการศึกษาที่แชร์ต่อรายละเอียดทุน Chevening ของรัฐบาลสหราชอาณาจักร พร้อมลิงก์เว็บไซต์ทางการ",
      input_type: "text",
      content_en: "Chevening Scholarships 2027/2028 — UK Government\nShared by: Scholarship.in.th (https://scholarship.in.th)\nProvider: UK Foreign, Commonwealth and Development Office\nApplication status for Thailand: Closed for 2027/2028\nAward: Tuition, monthly living stipend, return travel, and other allowances under the official terms\nEligibility: Eligible-country citizen; qualifying undergraduate degree completed at least 2 years before the deadline; at least 2,800 hours of post-degree work; commit to return home for 2 years; apply to 3 eligible UK master's courses and obtain an unconditional offer from one\nFees: Free to apply\nOfficial timeline: https://www.chevening.org/scholarships/application-timeline/",
      content_th: "ทุน Chevening Scholarships 2027/2028 โดยรัฐบาลสหราชอาณาจักร\nแชร์โดย: Scholarship.in.th (https://scholarship.in.th)\nผู้ให้ทุน: Foreign, Commonwealth and Development Office (FCDO)\nสถานะรับสมัครในประเทศไทย: ปิดรับสมัครรอบปี 2027/2028 แล้ว\nทุนครอบคลุม: ค่าเล่าเรียน ค่าครองชีพรายเดือน ค่าเดินทางไป-กลับ และค่าใช้จ่ายอื่นตามเงื่อนไขทางการ\nคุณสมบัติ: เป็นพลเมืองของประเทศที่มีสิทธิ์ จบปริญญาตรีที่ใช้สมัครปริญญาโทในสหราชอาณาจักรอย่างน้อย 2 ปีก่อนวันปิดรับ มีประสบการณ์ทำงานหลังจบปริญญาตรีอย่างน้อย 2,800 ชั่วโมง กลับประเทศอย่างน้อย 2 ปีหลังจบทุน สมัครหลักสูตรปริญญาโทในสหราชอาณาจักรที่เข้าเกณฑ์ 3 หลักสูตร และได้รับข้อเสนอรับเข้าแบบไม่มีเงื่อนไขจากอย่างน้อย 1 หลักสูตร\nค่าสมัคร: สมัครฟรี\nกำหนดการทางการ: https://www.chevening.org/scholarships/application-timeline/",
    },
    {
      label_en: "Demo 3: Credible Official Link",
      label_th: "ตัวอย่างที่ 3: ลิงก์ทางการที่น่าเชื่อถือ",
      description_en: "Official Japanese government Study in Japan (.go.jp) scholarship portal.",
      description_th: "ลิงก์เว็บไซต์ทางการของรัฐบาลญี่ปุ่น (.go.jp) สำหรับทุนการศึกษา MEXT",
      input_type: "url",
      url: "https://www.studyinjapan.go.jp/en/planning/scholarships/mext-scholarships/",
    },
    {
      label_en: "Demo 4: Suspicious Unverified Link",
      label_th: "ตัวอย่างที่ 4: ลิงก์น่าสงสัย",
      description_en: "Unverified .xyz fast-track scholarship domain not registered or backed by any official source.",
      description_th: "ลิงก์โดเมน .xyz ที่ไม่ทราบตัวตนและไม่พบแหล่งข้อมูลทางการรองรับ",
      input_type: "url",
      url: "https://fasttrack-scholarship-2026.xyz/claim-seat",
    },
    {
      label_en: "Demo 5: Thai Listing (OCSC)",
      label_th: "ตัวอย่างที่ 5: โพสต์ทุนไทย (ทุน ก.พ.)",
      description_en: "Thai-language listing for a specific OCSC 2569 scholarship with two closed application rounds.",
      description_th: "โพสต์ภาษาไทยแนะนำทุนรัฐบาลไทย (ทุน ก.พ. / OCSC) จากเว็บไซต์ข่าวการศึกษา",
      input_type: "text",
      content_en: "OCSC Scholarship for applicants admitted to a distinguished overseas institution (budget year 2569)\nShared by: Dek-D.com (https://www.dek-d.com/studyabroad)\nProvider: Office of the Civil Service Commission (OCSC)\nRound 1: 14 November 2025–30 January 2026 (3 awards)\nRound 2: 1 April–19 June 2026 (7 awards)\nOfficial announcement: https://www.ocsc.go.th/?p=114703&post_type=news",
      content_th: "ทุนบุคคลทั่วไปสำหรับผู้ที่ได้รับตอบรับจากสถาบันการศึกษาที่มีความโดดเด่นในต่างประเทศ ประจำปีงบประมาณ 2569\nแชร์โดย: Dek-D.com (https://www.dek-d.com/studyabroad)\nผู้ให้ทุน: สำนักงาน ก.พ. (OCSC)\nรอบที่ 1: 14 พฤศจิกายน 2568–30 มกราคม 2569 จำนวน 3 ทุน\nรอบที่ 2: 1 เมษายน–19 มิถุนายน 2569 จำนวน 7 ทุน\nประกาศทางการ: https://www.ocsc.go.th/?p=114703&post_type=news",
    },
  ];
  let selectedScreenshotFile = null;
  let previewObjectUrl = null;

  const I18N = {
    en: {
      appTitle: "StudySafe — Scholarship Evidence Checker",
      appSubtitle: "A research assistant, not a judge — gather independent evidence before you apply or pay.",
      topReport: "Report",
      demoLabel: "Quick Demo Scenarios",
      demoModeBanner: "Demo mode: saved search results are in use; checks are not live.",
      tabUrl: "Paste Link",
      tabText: "Paste Text",
      tabScreenshot: "Upload Screenshot (OCR)",
      labelUrl: "Scholarship Post URL",
      hintUrl: "Fetched safely by the server so you don't have to open unverified links directly.",
      labelText: "Paste Scholarship Post Text",
      labelFile: "Upload or Paste Screenshot Image (PNG / JPG)",
      dropzonePrompt: "Choose a file, drag & drop an image here, or press Ctrl+V / ⌘V to paste from clipboard.",
      btnClearScreenshot: "Clear",
      confidenceLabel: "Source confidence",
      confidenceNote: "Evidence coverage score, not a probability or guarantee.",
      statusEvidence: "Evidence found",
      statusInsufficient: "Not enough evidence",
      statusWarning: "Warning signs",
      missingTitle: "More information needed",
      missingPrompt: "The post did not include these details. Confirm them with the provider before relying on the result.",
      matchLabel: "Comparison",
      matchMatch: "Matches",
      matchMismatch: "Differs",
      matchPostMissing: "Missing from post",
      matchSourceMissing: "Missing from source",
      matchReview: "Needs review",
      reportEvidenceTitle: "Report this result or submit evidence",
      reportEvidenceNote: "Submissions are stored for review and do not automatically verify a source.",
      reportEvidenceButton: "Report / Submit Evidence",
      hintFile: "Extracts text via Gemini Vision (if configured) or local Tesseract OCR.",
      submit: "Check Evidence",
      checking: "Checking independent sources...",
      progressSteps: [
        "Extracting scholarship details...",
        "Checking poster identity & domain age...",
        "Searching independent official sources...",
        "Building evidence report...",
      ],
      progressDone: "Complete",
      eyebrow: "Evidence Report",
      secA: "A. Who is posting",
      lblPosterName: "Poster Name",
      lblPosterDomain: "Domain / Account",
      lblPosterType: "Classification",
      lblPosterAge: "Domain Registration / Age (RDAP)",
      lblPosterRep: "URL Reputation Check",
      secB: "B. Official source match",
      thField: "Field",
      thPost: "Post Says",
      thOfficial: "Official Page Says",
      secC: "C. Independent track record",
      secCEmpty: "No independent track-record links found.",
      secD: "D. Things to verify yourself",
      secE: "E. Where to confirm",
      secENoLinks: "No verified official links found to display.",
      secESources: "Official sources",
      applicationLabel: "Application",
    },
    th: {
      appTitle: "StudySafe — เครื่องมือตรวจสอบหลักฐานทุนการศึกษา",
      appSubtitle: "ผู้ช่วยค้นคว้าหลักฐาน ไม่ใช่ผู้ตัดสิน — รวบรวมข้อมูลจากแหล่งอิสระก่อนสมัครหรือโอนเงิน",
      topReport: "รายงาน",
      demoLabel: "ตัวอย่างทดสอบด่วน",
      demoModeBanner: "โหมดเดโม: ใช้ผลค้นหาที่บันทึกไว้ ไม่ใช่การค้นหาสด",
      tabUrl: "วางลิงก์",
      tabText: "วางข้อความ",
      tabScreenshot: "อัปโหลดภาพหน้าจอ (OCR)",
      labelUrl: "ลิงก์ของโพสต์ทุนการศึกษา",
      hintUrl: "ระบบจะดึงข้อมูลผ่านเซิร์ฟเวอร์อย่างปลอดภัย เพื่อไม่ให้คุณต้องกดเปิดลิงก์ที่ไม่รู้จักโดยตรง",
      labelText: "วางข้อความโพสต์ทุนการศึกษา",
      labelFile: "อัปโหลดหรือวางภาพหน้าจอ (PNG / JPG)",
      dropzonePrompt: "เลือกไฟล์ ลากวางรูปภาพที่นี่ หรือกด Ctrl+V / ⌘V เพื่อวางภาพจากคลิปบอร์ด",
      btnClearScreenshot: "ล้างภาพ",
      confidenceLabel: "ระดับความครอบคลุมของหลักฐาน",
      confidenceNote: "คะแนนแสดงความครอบคลุมของหลักฐาน ไม่ใช่ความน่าจะเป็นหรือการรับรอง",
      statusEvidence: "พบหลักฐานรองรับ",
      statusInsufficient: "หลักฐานยังไม่เพียงพอ",
      statusWarning: "พบสัญญาณเสี่ยง",
      missingTitle: "ต้องการข้อมูลเพิ่มเติม",
      missingPrompt: "โพสต์ไม่ได้ระบุข้อมูลเหล่านี้ โปรดยืนยันกับผู้ให้ทุนก่อนใช้ผลตรวจสอบ",
      matchLabel: "ผลเปรียบเทียบ",
      matchMatch: "ตรงกัน",
      matchMismatch: "ไม่ตรงกัน",
      matchPostMissing: "ไม่มีในโพสต์",
      matchSourceMissing: "ไม่มีในแหล่งข้อมูล",
      matchReview: "ต้องตรวจสอบเพิ่ม",
      reportEvidenceTitle: "รายงานผลนี้หรือส่งหลักฐาน",
      reportEvidenceNote: "ข้อมูลจะถูกเก็บไว้เพื่อตรวจสอบ และจะไม่ยืนยันแหล่งข้อมูลโดยอัตโนมัติ",
      reportEvidenceButton: "รายงาน / ส่งหลักฐาน",
      hintFile: "ดึงข้อความด้วย Gemini Vision (หากตั้งค่าไว้) หรือ Tesseract OCR",
      submit: "ตรวจสอบหลักฐาน",
      checking: "กำลังค้นหาและรวบรวมข้อมูลจากแหล่งอิสระ...",
      progressSteps: [
        "กำลังดึงรายละเอียดทุนการศึกษา...",
        "กำลังตรวจสอบผู้โพสต์และอายุโดเมน...",
        "กำลังค้นหาแหล่งข้อมูลทางการอิสระ...",
        "กำลังสรุปรายงานหลักฐาน...",
      ],
      progressDone: "เสร็จสิ้น",
      eyebrow: "รายงานหลักฐานประกอบการตรวจสอบ",
      secA: "A. ใครเป็นผู้โพสต์",
      lblPosterName: "ชื่อผู้โพสต์ / เพจ",
      lblPosterDomain: "โดเมน / บัญชี",
      lblPosterType: "ประเภทแหล่งที่มา",
      lblPosterAge: "อายุการจดทะเบียนโดเมน (RDAP)",
      lblPosterRep: "การตรวจสอบชื่อเสียง URL",
      secB: "B. การเทียบข้อมูลกับหน้าเว็บไซต์ทางการ",
      thField: "หัวข้อ",
      thPost: "ข้อมูลในโพสต์",
      thOfficial: "ข้อมูลจากเว็บไซต์ทางการ",
      secC: "C. ประวัติและร่องรอยจากแหล่งข้อมูลอิสระ",
      secCEmpty: "ไม่พบลิงก์ประวัติจากแหล่งข้อมูลอิสระ",
      secD: "D. สิ่งที่ควรตรวจสอบด้วยตนเอง",
      secE: "E. ช่องทางตรวจสอบยืนยัน",
      secENoLinks: "ไม่พบลิงก์เว็บไซต์ทางการที่ยืนยันได้",
      secESources: "แหล่งข้อมูลทางการ",
      applicationLabel: "สมัครทุน",
    },
  };

  const el = (id) => document.getElementById(id);

  function applyLanguage(lang) {
    uiLang = lang;
    const t = I18N[lang];
    el("app-title").textContent = t.appTitle;
    el("app-subtitle").textContent = t.appSubtitle;
    el("report-top-button").textContent = t.topReport;
    if (!el("demo-banner").classList.contains("hidden")) el("demo-banner").textContent = t.demoModeBanner;
    el("demo-label").textContent = t.demoLabel;
    el("tab-url").textContent = t.tabUrl;
    el("tab-text").textContent = t.tabText;
    el("tab-screenshot").textContent = t.tabScreenshot;
    el("label-url").textContent = t.labelUrl;
    el("hint-url").textContent = t.hintUrl;
    el("label-text").textContent = t.labelText;
    el("label-file").textContent = t.labelFile;
    el("dropzone-prompt").textContent = t.dropzonePrompt;
    el("btn-clear-screenshot").textContent = t.btnClearScreenshot;
    el("hint-file").textContent = t.hintFile;
    el("btn-submit").textContent = t.submit;
    el("rpt-eyebrow").textContent = t.eyebrow;
    el("sec-a-title").textContent = t.secA;
    el("lbl-poster-name").textContent = t.lblPosterName;
    el("lbl-poster-domain").textContent = t.lblPosterDomain;
    el("lbl-poster-type").textContent = t.lblPosterType;
    el("lbl-poster-age").textContent = t.lblPosterAge;
    el("lbl-poster-rep").textContent = t.lblPosterRep;
    el("sec-b-title").textContent = t.secB;
    el("th-field").textContent = t.thField;
    el("th-post").textContent = t.thPost;
    el("th-official").textContent = t.thOfficial;
    el("th-match").textContent = t.matchLabel;
    el("missing-info-title").textContent = t.missingTitle;
    el("missing-info-prompt").textContent = t.missingPrompt;
    el("report-evidence-title").textContent = t.reportEvidenceTitle;
    el("report-evidence-note").textContent = t.reportEvidenceNote;
    el("report-evidence-link").textContent = t.reportEvidenceButton;
    el("sec-c-title").textContent = t.secC;
    el("sec-d-title").textContent = t.secD;
    el("sec-e-title").textContent = t.secE;
    el("sec-e-sources-title").textContent = t.secESources;

    if (lang === "en") {
      el("btn-lang-en").className = "px-3 py-1 text-xs font-medium rounded-md bg-[#FFFFFF] text-[#17213C] shadow-sm";
      el("btn-lang-th").className = "px-3 py-1 text-xs font-medium rounded-md text-[#56627F] hover:text-[#17213C]";
    } else {
      el("btn-lang-th").className = "px-3 py-1 text-xs font-medium rounded-md bg-[#FFFFFF] text-[#17213C] shadow-sm";
      el("btn-lang-en").className = "px-3 py-1 text-xs font-medium rounded-md text-[#56627F] hover:text-[#17213C]";
    }

    el("btn-demo-1").textContent = lang === "en" ? demosData[0].label_en : demosData[0].label_th;
    el("btn-demo-2").textContent = lang === "en" ? demosData[1].label_en : demosData[1].label_th;
    el("btn-demo-3").textContent = lang === "en" ? demosData[2].label_en : demosData[2].label_th;
    el("btn-demo-4").textContent = lang === "en" ? demosData[3].label_en : demosData[3].label_th;
    el("btn-demo-5").textContent = lang === "en" ? demosData[4].label_en : demosData[4].label_th;
  }

  function switchTab(tab) {
    activeTab = tab;
    ["url", "text", "screenshot"].forEach((name) => {
      const btn = el(`tab-${name}`);
      const panel = el(`panel-${name}`);
      if (name === tab) {
        btn.className = "tab-btn py-2 px-3 text-sm font-medium rounded-md bg-[#FFFFFF] text-[#17213C] shadow-sm";
        panel.classList.remove("hidden");
      } else {
        btn.className = "tab-btn py-2 px-3 text-sm font-medium rounded-md text-[#56627F] hover:text-[#17213C]";
        panel.classList.add("hidden");
      }
    });
    el("error-box").classList.add("hidden");
  }

  function showError(msg) {
    const box = el("error-box");
    box.textContent = msg;
    box.classList.remove("hidden");
  }

  function renderReport(data, isDemo = false) {
    const t = I18N[data.report_lang || uiLang];
    el("report-container").classList.remove("hidden");
    el("report-evidence-cta").classList.toggle("hidden", isDemo);
    const reportParams = new URLSearchParams({ scholarship: data.header.scholarship_name, lang: data.report_lang || uiLang });
    if (data.section_b.url) reportParams.set("source_url", data.section_b.url);
    el("report-evidence-link").href = `/report?${reportParams.toString()}`;

    // Header
    el("rpt-title").textContent = data.header.scholarship_name;
    el("rpt-meta").textContent = [data.header.poster_display, data.header.input_checked, data.header.date_checked].filter(Boolean).join(" • ");
    el("rpt-coverage-badge").textContent = data.header.coverage_text;
    const confidenceCopy = I18N[data.report_lang || uiLang];
    el("rpt-confidence-badge").textContent = `${confidenceCopy.confidenceLabel}: ${data.header.source_confidence}% — ${confidenceCopy.confidenceNote}`;
    const applicationActions = el("rpt-application-actions");
    const applicationButtons = el("rpt-application-buttons");
    applicationButtons.innerHTML = "";
    el("rpt-application-title").textContent = t.applicationLabel;
    if (data.section_e.application_links && data.section_e.application_links.length) {
      applicationActions.classList.remove("hidden");
      data.section_e.application_links.forEach((lnk) => {
        const a = document.createElement("a");
        a.href = lnk.url;
        a.target = "_blank";
        a.rel = "noopener noreferrer";
        a.className = "inline-flex items-center rounded-lg bg-[#162768] px-4 py-2 text-sm text-white font-semibold hover:bg-[#0E1949] shadow-sm transition";
        a.textContent = lnk.label;
        applicationButtons.appendChild(a);
      });
    } else {
      applicationActions.classList.add("hidden");
    }

    const statusBadge = el("rpt-status-badge");
    const statusText = {
      evidence_found: t.statusEvidence,
      not_enough_evidence: t.statusInsufficient,
      warning_signs: t.statusWarning,
    };
    statusBadge.textContent = statusText[data.header.overall_status] || data.header.overall_status_label || data.header.overall_status;
    const summaryCard = el("report-summary-card");
    const summaryColors = {
      evidence_found: ["#f5f7fc", "#f2b925", "#162768"],
      not_enough_evidence: ["#fffbeb", "#f2b925", "#8a5b00"],
      warning_signs: ["#fff1f2", "#e8a09a", "#8b1e2d"],
    };
    const [cardBackground, cardBorder, cardAccent] = summaryColors[data.header.overall_status] || summaryColors.not_enough_evidence;
    summaryCard.style.backgroundColor = cardBackground;
    summaryCard.style.borderColor = cardBorder;
    summaryCard.style.borderLeftColor = cardAccent;
    if (data.header.overall_status === "evidence_found") {
      statusBadge.className = "px-3.5 py-2 rounded-lg border border-[#F2B925] bg-[#F5F7FC] text-[#162768] text-sm font-bold";
    } else if (data.header.overall_status === "warning_signs") {
      statusBadge.className = "px-3.5 py-2 rounded-lg border border-rose-300 bg-rose-50 text-rose-900 text-sm font-bold";
    } else {
      statusBadge.className = "px-3.5 py-2 rounded-lg border border-amber-300 bg-amber-50 text-amber-900 text-sm font-bold";
    }
    el("rpt-status-reason").textContent = data.header.overall_status_reason || "";

    const missingWrap = el("missing-info-wrap");
    const missingList = el("missing-info-list");
    missingList.innerHTML = "";
    if (data.header.missing_fields && data.header.missing_fields.length) {
      missingWrap.classList.remove("hidden");
      data.header.missing_fields.forEach((field) => {
        const li = document.createElement("li");
        li.textContent = field;
        missingList.appendChild(li);
      });
    } else {
      missingWrap.classList.add("hidden");
    }

    // Section A
    el("val-poster-name").textContent = data.section_a.name;
    el("val-poster-domain").textContent = data.section_a.domain_or_account;
    el("val-poster-type").textContent = data.section_a.poster_type_label;
    el("val-poster-age").textContent = data.section_a.age_info;
    el("val-poster-rep").textContent = data.section_a.reputation_status;

    // Section B
    const bLink = el("sec-b-link");
    const bTableWrap = el("sec-b-table-wrap");
    const bTbody = el("sec-b-tbody");
    bTbody.innerHTML = "";

    el("sec-b-note").textContent = data.section_b.note || "";
    if (data.section_b.found && data.section_b.url) {
      bLink.href = data.section_b.url;
      bLink.textContent = data.section_b.url;
      bLink.classList.remove("hidden");
    } else {
      bLink.classList.add("hidden");
    }

    if (data.section_b.found && data.section_b.comparison_rows && data.section_b.comparison_rows.length > 0) {
      bTableWrap.classList.remove("hidden");
      data.section_b.comparison_rows.forEach((row) => {
        const tr = document.createElement("tr");
        const tdField = document.createElement("td");
        tdField.className = "py-2 px-3 font-medium text-[#17213C]";
        tdField.textContent = row.field;

        const tdPost = document.createElement("td");
        tdPost.className = "py-2 px-3 text-[#293654]";
        tdPost.textContent = row.post_says;

        const tdOff = document.createElement("td");
        tdOff.className = "py-2 px-3 text-[#293654]";
        tdOff.textContent = row.official_says;

        const tdMatch = document.createElement("td");
        tdMatch.className = "py-2 px-3";
        const statusLabels = {
          match: t.matchMatch,
          mismatch: t.matchMismatch,
          post_missing: t.matchPostMissing,
          source_missing: t.matchSourceMissing,
          needs_review: t.matchReview,
        };
        const statusBadge = document.createElement("span");
        statusBadge.className = row.status === "match"
          ? "inline-block rounded px-2 py-1 text-xs font-semibold bg-emerald-100 text-emerald-900"
          : row.status === "mismatch"
            ? "inline-block rounded px-2 py-1 text-xs font-semibold bg-rose-100 text-rose-900"
            : "inline-block rounded px-2 py-1 text-xs font-semibold bg-amber-100 text-amber-900";
        statusBadge.textContent = statusLabels[row.status] || t.matchReview;
        tdMatch.appendChild(statusBadge);

        tr.appendChild(tdField);
        tr.appendChild(tdPost);
        tr.appendChild(tdOff);
        tr.appendChild(tdMatch);
        bTbody.appendChild(tr);
      });
    } else {
      bTableWrap.classList.add("hidden");
    }

    // Section C
    const cList = el("sec-c-list");
    cList.innerHTML = "";
    if (!data.section_c || data.section_c.length === 0) {
      const p = document.createElement("p");
      p.className = "text-[#56627F]";
      p.textContent = t.secCEmpty;
      cList.appendChild(p);
    } else {
      data.section_c.forEach((item) => {
        const card = document.createElement("div");
        card.className = "p-3 rounded-lg border border-[#D8DEEF] bg-[#E9EDF8] space-y-1";

        const top = document.createElement("div");
        top.className = "flex flex-wrap items-center justify-between gap-2";

        const a = document.createElement("a");
        a.href = item.url;
        a.target = "_blank";
        a.rel = "noopener noreferrer";
        a.className = "font-medium text-[#162768] hover:underline";
        a.textContent = item.title;

        const badge = document.createElement("span");
        badge.className = "px-2 py-0.5 text-xs font-medium rounded bg-[#D8DEEF] text-[#17213C]";
        badge.textContent = item.source_type_label || item.source_type;

        top.appendChild(a);
        top.appendChild(badge);
        card.appendChild(top);

        if (item.snippet) {
          const snip = document.createElement("p");
          snip.className = "text-xs text-[#56627F]";
          snip.textContent = item.snippet;
          card.appendChild(snip);
        }
        cList.appendChild(card);
      });
    }

    // Section D
    const dList = el("sec-d-list");
    dList.innerHTML = "";
    data.section_d.forEach((obs) => {
      const li = document.createElement("li");
      li.textContent = obs;
      dList.appendChild(li);
    });

    // Section E
    const eLinks = el("sec-e-links");
    eLinks.innerHTML = "";
    if (!data.section_e.official_links || data.section_e.official_links.length === 0) {
      const p = document.createElement("p");
      p.className = "text-[#56627F]";
      p.textContent = t.secENoLinks;
      eLinks.appendChild(p);
    } else {
      data.section_e.official_links.forEach((lnk) => {
        const div = document.createElement("div");
        const a = document.createElement("a");
        a.href = lnk.url;
        a.target = "_blank";
        a.rel = "noopener noreferrer";
        a.className = "text-[#162768] hover:underline font-medium break-all";
        a.textContent = `${lnk.label} — ${lnk.url}`;
        div.appendChild(a);
        eLinks.appendChild(div);
      });
    }

    const eGuidance = el("sec-e-guidance");
    eGuidance.innerHTML = "";
    (data.section_e.guidance || []).forEach((g) => {
      const li = document.createElement("li");
      li.textContent = g;
      eGuidance.appendChild(li);
    });

    el("aoc-title").textContent = data.section_e.aoc_1441.title;
    el("aoc-msg").textContent = data.section_e.aoc_1441.message;
    el("rpt-footer").textContent = data.footer_disclaimer;

    el("report-container").scrollIntoView({ behavior: "smooth", block: "start" });
  }

  let progressTimer = null;

  function startProgress() {
    const wrap = el("progress-wrap");
    const bar = el("progress-bar");
    const lbl = el("progress-label");
    const pct = el("progress-pct");
    const steps = I18N[uiLang].progressSteps;

    let currentPct = 12;
    let stepIdx = 0;
    wrap.classList.remove("hidden");
    bar.style.width = `${currentPct}%`;
    pct.textContent = `${currentPct}%`;
    lbl.textContent = steps[0];

    if (progressTimer) clearInterval(progressTimer);
    progressTimer = setInterval(() => {
      if (currentPct < 88) {
        currentPct = Math.min(88, currentPct + 7);
        stepIdx = Math.min(steps.length - 1, Math.floor((currentPct / 90) * steps.length));
        bar.style.width = `${currentPct}%`;
        pct.textContent = `${currentPct}%`;
        lbl.textContent = steps[stepIdx];
      }
    }, 450);
  }

  function stopProgress(success) {
    if (progressTimer) {
      clearInterval(progressTimer);
      progressTimer = null;
    }
    const wrap = el("progress-wrap");
    const bar = el("progress-bar");
    const lbl = el("progress-label");
    const pct = el("progress-pct");
    if (success) {
      bar.style.width = "100%";
      pct.textContent = "100%";
      lbl.textContent = I18N[uiLang].progressDone;
      setTimeout(() => wrap.classList.add("hidden"), 450);
    } else {
      wrap.classList.add("hidden");
    }
  }

  async function submitCheck(e) {
    if (e) e.preventDefault();
    el("error-box").classList.add("hidden");
    const btn = el("btn-submit");
    const status = el("status-msg");
    btn.disabled = true;
    status.textContent = I18N[uiLang].checking;
    let succeeded = false;

    try {
      let resp;
      if (activeTab === "screenshot") {
        const fileInput = el("input-file");
        const fileToUpload = selectedScreenshotFile || (fileInput.files && fileInput.files[0]);
        if (!fileToUpload) {
          showError(uiLang === "en" ? "Please select or paste a screenshot image first." : "กรุณาเลือกหรือวางภาพหน้าจอก่อน");
          return;
        }
        startProgress();
        const fd = new FormData();
        fd.append("file", fileToUpload, fileToUpload.name || "screenshot.png");
        fd.append("lang", uiLang);
        resp = await fetch("/api/check/upload", { method: "POST", body: fd });
      } else {
        const content = activeTab === "url" ? el("input-url").value.trim() : el("input-text").value.trim();
        if (!content) {
          showError(uiLang === "en" ? "Please enter a link or text to check." : "กรุณาวางลิงก์หรือข้อความที่ต้องการตรวจสอบ");
          return;
        }
        startProgress();
        resp = await fetch("/api/check", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ input_type: activeTab, content, lang: uiLang }),
        });
      }

      const payload = await resp.json();
      if (!resp.ok) {
        const msg = payload?.detail?.message || payload?.detail || "Request failed.";
        showError(msg);
        return;
      }
      succeeded = true;
      renderReport(payload);
    } catch (err) {
      showError(`Network error: ${err.message}`);
    } finally {
      stopProgress(succeeded);
      btn.disabled = false;
      status.textContent = "";
    }
  }

  function buildDemoReport(index) {
    const lang = uiLang;
    const examples = [
      {
        title: ["Global Future Leaders Fast-Track Scholarship 2026", "ทุน Global Future Leaders Fast-Track Scholarship 2026"],
        poster: ["Global Edu FastTrack", "Global Edu FastTrack"],
        domain: "global-edu-fasttrack-2026.xyz",
        type: ["Unknown account or unverified website", "บัญชีหรือเว็บไซต์ที่ยังไม่ยืนยัน"],
        status: "warning_signs",
        reason: ["This post asks for a 1,500 THB upfront fee and passport/national ID scans through private LINE chat, and promises a guaranteed award. No official source supports these claims.", "โพสต์นี้เรียกเก็บเงินล่วงหน้า 1,500 บาท ขอสำเนาพาสปอร์ตและบัตรประชาชนผ่านแชท LINE ส่วนตัว และรับประกันว่าจะได้ทุน โดยไม่มีแหล่งทางการรองรับคำกล่าวอ้างเหล่านี้"],
        confidence: 0,
        flags: ["This post mentions a 1,500 THB processing fee.", "It directs applicants to private LINE chat.", "It asks for passport and national ID scans."],
        flags_th: ["โพสต์นี้กล่าวถึงค่าดำเนินการ 1,500 บาท", "ให้ติดต่อผ่านแชท LINE ส่วนตัว", "ขอสำเนาพาสปอร์ตและบัตรประชาชน"],
      },
      {
        title: ["Chevening Scholarships 2027/2028", "ทุน Chevening Scholarships 2027/2028"],
        poster: ["Scholarship.in.th", "Scholarship.in.th"],
        domain: "scholarship.in.th",
        type: ["Known agency or scholarship aggregator", "เว็บไซต์รวบรวมทุนที่รู้จัก"],
        status: "evidence_found",
        reason: ["Applications for 2027/28 in Thailand are closed. See the linked official pages for award, eligibility, and fee details.", "การสมัครปี 2027/28 ในประเทศไทยปิดแล้ว ดูข้อมูลทุน คุณสมบัติ และค่าธรรมเนียมได้จากหน้าเว็บทางการที่ลิงก์ไว้"],
        confidence: 100,
        confidenceReason: ["The linked official pages cover the four details shown below.", "หน้าเว็บทางการที่ลิงก์ไว้มีข้อมูลทั้งสี่รายการด้านล่าง"],
        source: { title: "Chevening application timeline", url: "https://www.chevening.org/scholarships/application-timeline/", type: "government" },
        extraSources: [{ title: "Chevening in Thailand", url: "https://www.chevening.org/scholarship/thailand/", type: "government" }, { title: "Chevening eligibility", url: "https://www.chevening.org/resource-hub/guidance/eligibility/", type: "government" }, { title: "What a Chevening Scholarship covers", url: "https://www.chevening.org/faqs/what-does-a-chevening-scholarship-cover/", type: "government" }, { title: "Chevening application criteria", url: "https://www.chevening.org/resource-hub/guidance/application-criteria/", type: "government" }],
        rows: [
          ["Application status", "สถานะรับสมัคร", "Closed for 2027/2028 in Thailand", "Closed for 2027/2028 in Thailand", "match"],
          ["Award", "ทุนครอบคลุม", "Tuition, monthly stipend, return travel, and other official allowances", "Tuition, monthly stipend, return travel, and other official allowances", "match"],
          ["Eligibility", "คุณสมบัติ", "Eligible citizenship, qualifying degree, 2,800 work hours, 2-year return commitment, 3 UK master's courses, and one unconditional offer", "Eligible citizenship, qualifying degree, 2,800 work hours, 2-year return commitment, 3 UK master's courses, and one unconditional offer", "match"],
          ["Fees", "ค่าสมัคร", "Free to apply", "Applying is free; Chevening does not endorse paid application support", "match"],
        ],
      },
      {
        title: ["MEXT Scholarship information portal", "เว็บไซต์ข้อมูลทุน MEXT"],
        poster: ["Study in Japan", "Study in Japan"],
        domain: "studyinjapan.go.jp",
        type: ["Official provider", "เว็บไซต์ทางการ"],
        status: "evidence_found",
        confidence: 100,
        source: { title: "Japanese Government (MEXT) Scholarship", url: "https://www.studyinjapan.go.jp/en/planning/scholarships/mext-scholarships/", type: "government" },
        confidenceReason: ["The linked official page covers scholarship types, stipend, tuition, travel, and application routes.", "หน้าเว็บทางการที่ลิงก์ไว้มีข้อมูลประเภททุน เงินรายเดือน ค่าเล่าเรียน การเดินทาง และช่องทางสมัคร"],
        reason: ["The linked Study in Japan page is the official MEXT information page. Requirements depend on the scholarship category and current guidelines.", "ลิงก์ Study in Japan เป็นหน้าแหล่งข้อมูลทุน MEXT ทางการ คุณสมบัติขึ้นอยู่กับประเภททุนและแนวทางฉบับล่าสุด"],
        rows: [
          ["Scholarship types", "ประเภททุน", "Seven categories, with embassy or university recommendation routes", "Seven categories, with embassy or university recommendation routes", "match"],
          ["Monthly allowance", "เงินรายเดือน", "Undergraduate ¥117,000; research ¥143,000–145,000; YLP ¥242,000", "Undergraduate ¥117,000; research ¥143,000–145,000; YLP ¥242,000", "match"],
          ["Tuition and travel", "ค่าเล่าเรียนและการเดินทาง", "Tuition exempted and round-trip airfare provided under listed MEXT terms", "Tuition exempted and round-trip airfare provided under listed MEXT terms", "match"],
          ["Eligibility", "คุณสมบัติ", "Requirements vary by category; undergraduates must be under 25 and have completed 12 years of schooling", "Requirements vary by category; undergraduates must be under 25 and have completed 12 years of schooling", "match"],
        ],
      },
      {
        title: ["Fast-track scholarship claim", "ข้อเสนอทุนเร่งด่วน"],
        poster: ["FastTrack Scholarship", "FastTrack Scholarship"],
        domain: "fasttrack-scholarship-2026.xyz",
        type: ["Unknown account or unverified website", "บัญชีหรือเว็บไซต์ที่ยังไม่ยืนยัน"],
        status: "not_enough_evidence",
        reason: ["This unfamiliar URL has no confirmed provider identity or official source match. The URL alone does not prove fraud; verify the provider before sharing data or paying.", "URL นี้ไม่คุ้นเคยและยังยืนยันตัวผู้ให้ทุนหรือแหล่งทางการที่ตรงกันไม่ได้ URL เพียงอย่างเดียวยังพิสูจน์ว่าเป็นการหลอกลวงไม่ได้ ควรตรวจสอบผู้ให้ทุนก่อนส่งข้อมูลหรือชำระเงิน"],
        confidence: 10,
        flags: ["No independent official source was found.", "The URL alone cannot establish whether the offer is genuine or fraudulent.", "Verify the provider before sharing personal or payment information."],
        flags_th: ["ไม่พบแหล่งข้อมูลทางการอิสระ", "URL เพียงอย่างเดียวไม่สามารถยืนยันได้ว่าข้อเสนอนี้เป็นของจริงหรือหลอกลวง", "ตรวจสอบผู้ให้ทุนก่อนส่งข้อมูลส่วนตัวหรือชำระเงิน"],
      },
      {
        title: ["OCSC Scholarship for Overseas University Admits (2569)", "ทุนบุคคลทั่วไปสำหรับผู้ได้รับตอบรับจากสถาบันต่างประเทศ (2569)"],
        poster: ["Dek-D.com", "Dek-D.com"],
        domain: "dek-d.com",
        type: ["Known agency or scholarship aggregator", "เว็บไซต์รวบรวมทุนที่รู้จัก"],
        status: "not_enough_evidence",
        reason: ["The OCSC announcement confirms this 2569 scholarship and two application rounds totaling 10 awards. Both rounds have closed, so this is not an active application opportunity. Check the official announcement for the full terms.", "ประกาศสำนักงาน ก.พ. ยืนยันทุนปี 2569 นี้และการเปิดรับ 2 รอบ รวม 10 ทุน แต่ทั้งสองรอบปิดแล้ว จึงไม่ใช่โอกาสสมัครที่ยังเปิดอยู่ โปรดดูเงื่อนไขทั้งหมดในประกาศทางการ"],
        confidence: 70,
        source: { title: "OCSC 2569 scholarship announcement", url: "https://www.ocsc.go.th/?p=114703&post_type=news", type: "government" },
        rows: [
          ["Application dates", "ช่วงเวลารับสมัคร", "Not stated in the post", "Round 1: 14 Nov 2025–30 Jan 2026 (3 awards); Round 2: 1 Apr–19 Jun 2026 (7 awards)", "post_missing"],
          ["Status", "สถานะ", "Scholarship listing", "Both 2569 application rounds are closed", "post_missing"],
          ["Award and eligibility", "มูลค่าทุนและคุณสมบัติ", "General OCSC scholarship", "This is a specific overseas admission scholarship; see the OCSC announcement for its detailed terms", "needs_review"],
        ],
      },
    ][index];

    const links = [examples.source, ...(examples.extraSources || [])].filter(Boolean).map((source) => ({ label: source.title, url: source.url, source_type: source.type }));
    const sourceTypeLabel = lang === "en" ? "Government" : "หน่วยงานรัฐ";
    const rows = (examples.rows || []).map(([fieldEn, fieldTh, postSays, officialSays, rowStatus = "match"]) => ({
      field: lang === "en" ? fieldEn : fieldTh,
      post_says: postSays,
      official_says: officialSays,
      status: rowStatus,
    }));
    const statusLabels = {
      en: { evidence_found: "Evidence found", not_enough_evidence: "Not enough evidence", warning_signs: "Warning signs" },
      th: { evidence_found: "พบหลักฐานรองรับ", not_enough_evidence: "หลักฐานยังไม่เพียงพอ", warning_signs: "พบสัญญาณเสี่ยง" },
    };
    const reasons = examples.flags ? (lang === "en" ? examples.flags : examples.flags_th) : [];
    const scamNextSteps = index === 0
      ? [lang === "en"
        ? "If you already paid or shared information: contact your bank and AOC 1441 immediately to request help stopping the transfer; report it to police and keep transfer receipts, chat screenshots, profile details, and account numbers."
        : "หากโอนเงินหรือส่งข้อมูลไปแล้ว: ติดต่อธนาคารและ AOC 1441 ทันทีเพื่อขอความช่วยเหลือระงับธุรกรรม แจ้งความกับตำรวจ และเก็บสลิป ภาพแชท รายละเอียดโปรไฟล์ และเลขบัญชีไว้เป็นหลักฐาน"]
      : [];

    return {
      report_lang: lang,
      header: {
        scholarship_name: examples.title[lang === "en" ? 0 : 1],
        poster_display: `${examples.poster[lang === "en" ? 0 : 1]} (${examples.domain})`,
        input_checked: lang === "en" ? (examples.source ? "Official source comparison" : "Post details") : (examples.source ? "เปรียบเทียบแหล่งทางการ" : "รายละเอียดโพสต์"),
        date_checked: "",
        independent_sources_count: links.length,
        coverage_text: lang === "en" ? `${links.length} source${links.length === 1 ? "" : "s"}` : `แหล่งข้อมูล ${links.length} แหล่ง`,
        source_confidence: examples.confidence,
        source_confidence_reason: examples.confidenceReason?.[lang === "en" ? 0 : 1] || "",
        overall_status: examples.status,
        overall_status_label: statusLabels[lang][examples.status],
        overall_status_reason: examples.reason[lang === "en" ? 0 : 1],
      },
      section_a: {
        name: examples.poster[lang === "en" ? 0 : 1],
        domain_or_account: examples.domain,
        age_info: lang === "en" ? "Not checked" : "ไม่ได้ตรวจสอบ",
        poster_type: index === 2 ? "official_provider" : ([1, 4].includes(index) ? "known_agency_or_aggregator" : "unknown_account_or_site"),
        poster_type_label: examples.type[lang === "en" ? 0 : 1],
        reputation_status: lang === "en" ? "Not checked" : "ไม่ได้ตรวจสอบ",
      },
      section_b: {
        found: links.length > 0,
        url: examples.source?.url || null,
        note: links.length
          ? ""
          : (lang === "en" ? "No official sources found." : "ไม่พบแหล่งข้อมูลทางการ"),
        comparison_rows: rows,
      },
      section_c: links.map((link) => ({
        title: link.label,
        url: link.url,
        source_type: "government",
        source_type_label: sourceTypeLabel,
        snippet: "",
      })),
      section_d: [...(reasons.length ? reasons : [examples.reason[lang === "en" ? 0 : 1]]), ...scamNextSteps],
      section_e: {
        official_links: index === 0
          ? [
              { label: lang === "en" ? "Bank of Thailand: What to do after a financial scam" : "ธนาคารแห่งประเทศไทย: วิธีรับมือเมื่อถูกหลอกทางการเงิน", url: "https://www.bot.or.th/th/research-and-publications/articles-and-publications/bot-magazine-issues/phrasiam-69-1/Financial-fraud-in-the-age-of-AI.html", source_type: "government" },
              { label: lang === "en" ? "Official online police report" : "แจ้งความออนไลน์กับตำรวจ", url: "https://www.thaipoliceonline.go.th/", source_type: "government" },
            ]
          : links,
        application_links: index === 1
          ? [{ label: lang === "en" ? "Open the Chevening application form" : "เปิดแบบฟอร์มสมัคร Chevening", url: "https://www.chevening.org/apply/" }]
          : index === 2
            ? [{ label: lang === "en" ? "View MEXT application routes and instructions" : "ดูช่องทางและคำแนะนำการสมัคร MEXT", url: "https://www.studyinjapan.go.jp/en/planning/scholarships/mext-scholarships/" }]
            : [],
        aoc_1441: {
          title: lang === "en" ? "Thailand Anti-Online Scam Operation Center (AOC 1441)" : "ศูนย์ปฏิบัติการแก้ไขปัญหาอาชญากรรมออนไลน์ (AOC 1441)",
          hotline: "1441",
          message: index === 0
            ? (lang === "en" ? "If money was transferred, contact your bank and AOC 1441 right away." : "หากมีการโอนเงิน โปรดติดต่อธนาคารและ AOC 1441 ทันที")
            : (lang === "en" ? "If you have transferred money or shared sensitive information, contact the relevant official agencies immediately." : "หากโอนเงินหรือส่งข้อมูลสำคัญไปแล้ว โปรดติดต่อหน่วยงานทางการที่เกี่ยวข้องทันที"),
        },
        guidance: lang === "en"
          ? ["Check the provider's official page before acting on a scholarship post.", "Do not pay fees or share sensitive documents until the provider is confirmed."]
          : ["ตรวจสอบหน้าเว็บทางการก่อนดำเนินการกับโพสต์ทุน", "อย่าชำระค่าธรรมเนียมหรือส่งเอกสารสำคัญจนกว่าจะยืนยันผู้ให้ทุนได้"],
      },
      footer_disclaimer: "",
    };
  }

  function runDemo(index) {
    const demo = demosData[index];
    if (!demo) return;
    if (demo.input_type === "url") {
      switchTab("url");
      el("input-url").value = demo.url || "";
      el("input-url").focus();
    } else {
      switchTab("text");
      el("input-text").value = uiLang === "en" ? demo.content_en : demo.content_th;
      el("input-text").focus();
    }
    el("error-box").classList.add("hidden");
    renderReport(buildDemoReport(index), true);
  }

  function formatBytes(bytes) {
    if (!Number.isFinite(bytes) || bytes <= 0) return "";
    if (bytes < 1024) return `${bytes} B`;
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
    return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
  }

  function clearScreenshotFile() {
    selectedScreenshotFile = null;
    if (previewObjectUrl) {
      URL.revokeObjectURL(previewObjectUrl);
      previewObjectUrl = null;
    }
    el("input-file").value = "";
    el("screenshot-preview-img").src = "";
    el("screenshot-preview-name").textContent = "";
    el("screenshot-preview-meta").textContent = "";
    el("screenshot-preview-wrap").classList.add("hidden");
  }

  function setScreenshotFile(file) {
    if (!file || !file.type || !file.type.startsWith("image/")) {
      showError(uiLang === "en" ? "Please provide a valid image file (PNG, JPG, etc.)." : "กรุณาเลือกหรือวางไฟล์รูปภาพที่ถูกต้อง");
      return;
    }
    el("error-box").classList.add("hidden");
    if (previewObjectUrl) {
      URL.revokeObjectURL(previewObjectUrl);
    }
    selectedScreenshotFile = file;
    previewObjectUrl = URL.createObjectURL(file);
    el("screenshot-preview-img").src = previewObjectUrl;
    el("screenshot-preview-name").textContent = file.name || "pasted-screenshot.png";
    el("screenshot-preview-meta").textContent = [file.type, formatBytes(file.size)].filter(Boolean).join(" • ");
    el("screenshot-preview-wrap").classList.remove("hidden");
  }

  function handlePasteImage(e) {
    const cd = e.clipboardData;
    if (!cd) return;

    let imageFile = null;
    if (cd.items) {
      for (const item of cd.items) {
        if (item.kind === "file" && item.type.startsWith("image/")) {
          imageFile = item.getAsFile();
          break;
        }
      }
    }
    if (!imageFile && cd.files && cd.files.length > 0) {
      for (const f of cd.files) {
        if (f.type && f.type.startsWith("image/")) {
          imageFile = f;
          break;
        }
      }
    }
    if (!imageFile) return;

    e.preventDefault();
    const ext = (imageFile.type.split("/")[1] || "png").split(";")[0];
    const namedFile =
      imageFile.name && imageFile.name !== "image.png"
        ? imageFile
        : new File([imageFile], `pasted-screenshot.${ext}`, { type: imageFile.type || "image/png" });

    if (activeTab !== "screenshot") {
      switchTab("screenshot");
    }
    setScreenshotFile(namedFile);
  }

  el("btn-lang-en").addEventListener("click", () => applyLanguage("en"));
  el("btn-lang-th").addEventListener("click", () => applyLanguage("th"));
  el("tab-url").addEventListener("click", () => switchTab("url"));
  el("tab-text").addEventListener("click", () => switchTab("text"));
  el("tab-screenshot").addEventListener("click", () => switchTab("screenshot"));
  el("input-file").addEventListener("change", (e) => {
    const file = e.target.files && e.target.files[0];
    if (file) {
      setScreenshotFile(file);
    } else {
      clearScreenshotFile();
    }
  });
  el("btn-clear-screenshot").addEventListener("click", clearScreenshotFile);

  const dropzone = el("screenshot-dropzone");
  dropzone.addEventListener("dragover", (e) => {
    e.preventDefault();
    dropzone.classList.add("border-[#162768]", "bg-[#E9EDF8]");
  });
  dropzone.addEventListener("dragleave", () => {
    dropzone.classList.remove("border-[#162768]", "bg-[#E9EDF8]");
  });
  dropzone.addEventListener("drop", (e) => {
    e.preventDefault();
    dropzone.classList.remove("border-[#162768]", "bg-[#E9EDF8]");
    const file = e.dataTransfer && e.dataTransfer.files && e.dataTransfer.files[0];
    if (file) {
      el("input-file").value = "";
      setScreenshotFile(file);
    }
  });

  document.addEventListener("paste", handlePasteImage);
  el("check-form").addEventListener("submit", submitCheck);
  el("btn-demo-1").addEventListener("click", () => runDemo(0));
  el("btn-demo-2").addEventListener("click", () => runDemo(1));
  el("btn-demo-3").addEventListener("click", () => runDemo(2));
  el("btn-demo-4").addEventListener("click", () => runDemo(3));
  el("btn-demo-5").addEventListener("click", () => runDemo(4));

  applyLanguage("en");
  switchTab("text");
  fetch("/api/config")
    .then((response) => (response.ok ? response.json() : null))
    .then((config) => {
      const banner = el("demo-banner");
      if (config && config.demo_mode) {
        banner.textContent = I18N[uiLang].demoModeBanner;
        banner.classList.remove("hidden");
      }
    })
    .catch(() => {});
})();
