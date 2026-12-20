(() => {
  let uiLang = "en";
  let activeTab = "text";
  let demosData = [];

  const I18N = {
    en: {
      appTitle: "StudySafe — Scholarship Evidence Checker",
      appSubtitle: "A research assistant, not a judge — gather independent evidence before you apply or pay.",
      demoLabel: "Quick Demo Scenarios",
      tabUrl: "Paste Link",
      tabText: "Paste Text",
      tabScreenshot: "Upload Screenshot (OCR)",
      labelUrl: "Scholarship Post URL",
      hintUrl: "Fetched safely by the server so you don't have to open unverified links directly.",
      labelText: "Paste Scholarship Post Text",
      labelFile: "Upload Screenshot Image (PNG / JPG)",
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
    },
    th: {
      appTitle: "StudySafe — เครื่องมือตรวจสอบหลักฐานทุนการศึกษา",
      appSubtitle: "ผู้ช่วยค้นคว้าหลักฐาน ไม่ใช่ผู้ตัดสิน — รวบรวมข้อมูลจากแหล่งอิสระก่อนสมัครหรือโอนเงิน",
      demoLabel: "ตัวอย่างทดสอบด่วน",
      tabUrl: "วางลิงก์",
      tabText: "วางข้อความ",
      tabScreenshot: "อัปโหลดภาพหน้าจอ (OCR)",
      labelUrl: "ลิงก์ของโพสต์ทุนการศึกษา",
      hintUrl: "ระบบจะดึงข้อมูลผ่านเซิร์ฟเวอร์อย่างปลอดภัย เพื่อไม่ให้คุณต้องกดเปิดลิงก์ที่ไม่รู้จักโดยตรง",
      labelText: "วางข้อความโพสต์ทุนการศึกษา",
      labelFile: "อัปโหลดภาพหน้าจอ (PNG / JPG)",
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
    },
  };

  const el = (id) => document.getElementById(id);

  function applyLanguage(lang) {
    uiLang = lang;
    const t = I18N[lang];
    el("app-title").textContent = t.appTitle;
    el("app-subtitle").textContent = t.appSubtitle;
    el("demo-label").textContent = t.demoLabel;
    el("tab-url").textContent = t.tabUrl;
    el("tab-text").textContent = t.tabText;
    el("tab-screenshot").textContent = t.tabScreenshot;
    el("label-url").textContent = t.labelUrl;
    el("hint-url").textContent = t.hintUrl;
    el("label-text").textContent = t.labelText;
    el("label-file").textContent = t.labelFile;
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
    el("sec-c-title").textContent = t.secC;
    el("sec-d-title").textContent = t.secD;
    el("sec-e-title").textContent = t.secE;

    if (lang === "en") {
      el("btn-lang-en").className = "px-3 py-1 text-xs font-medium rounded-md bg-[#FFFDF9] text-[#2C2520] shadow-sm";
      el("btn-lang-th").className = "px-3 py-1 text-xs font-medium rounded-md text-[#6B5E53] hover:text-[#2C2520]";
    } else {
      el("btn-lang-th").className = "px-3 py-1 text-xs font-medium rounded-md bg-[#FFFDF9] text-[#2C2520] shadow-sm";
      el("btn-lang-en").className = "px-3 py-1 text-xs font-medium rounded-md text-[#6B5E53] hover:text-[#2C2520]";
    }

    if (demosData.length >= 5) {
      el("btn-demo-1").textContent = lang === "en" ? demosData[0].label_en : demosData[0].label_th;
      el("btn-demo-2").textContent = lang === "en" ? demosData[1].label_en : demosData[1].label_th;
      el("btn-demo-3").textContent = lang === "en" ? demosData[2].label_en : demosData[2].label_th;
      el("btn-demo-4").textContent = lang === "en" ? demosData[3].label_en : demosData[3].label_th;
      el("btn-demo-5").textContent = lang === "en" ? demosData[4].label_en : demosData[4].label_th;
    }
  }

  function switchTab(tab) {
    activeTab = tab;
    ["url", "text", "screenshot"].forEach((name) => {
      const btn = el(`tab-${name}`);
      const panel = el(`panel-${name}`);
      if (name === tab) {
        btn.className = "tab-btn py-2 px-3 text-sm font-medium rounded-md bg-[#FFFDF9] text-[#2C2520] shadow-sm";
        panel.classList.remove("hidden");
      } else {
        btn.className = "tab-btn py-2 px-3 text-sm font-medium rounded-md text-[#6B5E53] hover:text-[#2C2520]";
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

  function renderReport(data) {
    const t = I18N[data.report_lang || uiLang];
    el("report-container").classList.remove("hidden");

    // Header
    el("rpt-title").textContent = data.header.scholarship_name;
    el("rpt-meta").textContent = `${data.header.poster_display} • ${data.header.input_checked} • ${data.header.date_checked}`;
    el("rpt-coverage-badge").textContent = data.header.coverage_text;

    const statusBadge = el("rpt-status-badge");
    statusBadge.textContent = data.header.overall_status_label || data.header.overall_status;
    if (data.header.overall_status === "evidence_found") {
      statusBadge.className = "px-3.5 py-2 rounded-lg border border-emerald-300 bg-emerald-50 text-emerald-900 text-sm font-bold";
    } else if (data.header.overall_status === "warning_signs") {
      statusBadge.className = "px-3.5 py-2 rounded-lg border border-rose-300 bg-rose-50 text-rose-900 text-sm font-bold";
    } else {
      statusBadge.className = "px-3.5 py-2 rounded-lg border border-amber-300 bg-amber-50 text-amber-900 text-sm font-bold";
    }
    el("rpt-status-reason").textContent = data.header.overall_status_reason || "";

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
        tdField.className = "py-2 px-3 font-medium text-slate-800";
        tdField.textContent = row.field;

        const tdPost = document.createElement("td");
        tdPost.className = "py-2 px-3 text-slate-700";
        tdPost.textContent = row.post_says;

        const tdOff = document.createElement("td");
        tdOff.className = "py-2 px-3 text-slate-700";
        tdOff.textContent = row.official_says;

        tr.appendChild(tdField);
        tr.appendChild(tdPost);
        tr.appendChild(tdOff);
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
      p.className = "text-slate-500";
      p.textContent = t.secCEmpty;
      cList.appendChild(p);
    } else {
      data.section_c.forEach((item) => {
        const card = document.createElement("div");
        card.className = "p-3 rounded-lg border border-[#E8E0D5] bg-[#F5EFE6] space-y-1";

        const top = document.createElement("div");
        top.className = "flex flex-wrap items-center justify-between gap-2";

        const a = document.createElement("a");
        a.href = item.url;
        a.target = "_blank";
        a.rel = "noopener noreferrer";
        a.className = "font-medium text-[#7C5C3E] hover:underline";
        a.textContent = item.title;

        const badge = document.createElement("span");
        badge.className = "px-2 py-0.5 text-xs font-medium rounded bg-[#E8E0D5] text-[#2C2520]";
        badge.textContent = item.source_type_label || item.source_type;

        top.appendChild(a);
        top.appendChild(badge);
        card.appendChild(top);

        if (item.snippet) {
          const snip = document.createElement("p");
          snip.className = "text-xs text-slate-600";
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
      p.className = "text-slate-500";
      p.textContent = t.secENoLinks;
      eLinks.appendChild(p);
    } else {
      data.section_e.official_links.forEach((lnk) => {
        const div = document.createElement("div");
        const a = document.createElement("a");
        a.href = lnk.url;
        a.target = "_blank";
        a.rel = "noopener noreferrer";
        a.className = "text-[#7C5C3E] hover:underline font-medium break-all";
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
        if (!fileInput.files || fileInput.files.length === 0) {
          showError(uiLang === "en" ? "Please select a screenshot image first." : "กรุณาเลือกไฟล์ภาพหน้าจอก่อน");
          return;
        }
        startProgress();
        const fd = new FormData();
        fd.append("file", fileInput.files[0]);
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

  async function loadDemos() {
    try {
      const resp = await fetch("/api/demos");
      if (resp.ok) {
        const data = await resp.json();
        demosData = data.demos || [];
        applyLanguage(uiLang);
      }
    } catch (_) {}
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
  }

  el("btn-lang-en").addEventListener("click", () => applyLanguage("en"));
  el("btn-lang-th").addEventListener("click", () => applyLanguage("th"));
  el("tab-url").addEventListener("click", () => switchTab("url"));
  el("tab-text").addEventListener("click", () => switchTab("text"));
  el("tab-screenshot").addEventListener("click", () => switchTab("screenshot"));
  el("check-form").addEventListener("submit", submitCheck);
  el("btn-demo-1").addEventListener("click", () => runDemo(0));
  el("btn-demo-2").addEventListener("click", () => runDemo(1));
  el("btn-demo-3").addEventListener("click", () => runDemo(2));
  el("btn-demo-4").addEventListener("click", () => runDemo(3));
  el("btn-demo-5").addEventListener("click", () => runDemo(4));

  applyLanguage("en");
  switchTab("text");
  loadDemos();
})();
