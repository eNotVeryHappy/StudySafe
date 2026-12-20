(() => {
  const TABS = ["text", "url", "screenshot", "parent"];
  const POLICE_URL = "https://www.thaipoliceonline.go.th";

  let uiLang = (navigator.language || "").toLowerCase().startsWith("en") ? "en" : "th";
  let activeTab = "text";
  let demosData = [];
  let demoMode = false;
  let checklist = { th: [], en: [] };
  const parentAnswers = {};
  let lastResult = null; // { kind: "post" | "parent", data, input }

  const I18N = {
    th: {
      pageTitle: "StudySafe — ตรวจหลักฐานทุนการศึกษา",
      skip: "ข้ามไปที่เนื้อหา",
      appSubtitle: "ผู้ช่วยหาหลักฐาน ไม่ใช่ผู้ตัดสิน — ตรวจก่อนสมัครหรือโอนเงิน",
      langLabel: "ภาษา",
      inputHeading: "เลือกสิ่งที่จะตรวจ",
      demoBanner: "โหมดเดโม: ใช้ผลค้นหาที่บันทึกไว้ล่วงหน้า ไม่ได้ค้นสดจากอินเทอร์เน็ต",
      tabText: "วางข้อความโพสต์",
      tabUrl: "วางลิงก์",
      tabScreenshot: "รูปหน้าจอ",
      tabParent: "ผู้ปกครอง",
      labelText: "วางข้อความโพสต์ทุน (จาก Facebook, LINE, TikTok หรืออีเมล)",
      labelUrl: "ลิงก์ของโพสต์หรือเว็บทุน",
      hintUrl: "เซิร์ฟเวอร์จะเปิดลิงก์ให้ คุณไม่ต้องกดเปิดลิงก์ที่ไม่รู้จักเอง",
      labelFile: "อัปโหลดรูปหน้าจอโพสต์ (PNG, JPG หรือ WebP)",
      hintFile: "ไม่เก็บรูปหลังตรวจเสร็จ ควรปิดชื่อ เบอร์โทร และเลขบัตรก่อนอัปโหลด",
      parentIntro: "สำหรับพ่อแม่ที่ได้ยินว่า \"ลูกได้ทุน ต้องโอนเงินหรือโชว์ statement\" เล่าสิ่งที่ลูกบอก แล้วตอบคำถาม 6 ข้อ",
      labelStory: "ลูกบอกว่าอะไร",
      storyPlaceholder: "เช่น ลูกบอกได้ทุนญี่ปุ่น ต้องโอน 3 แสนเข้าบัญชีค้ำประกัน",
      checklistHint: "ตอบเท่าที่รู้ ไม่แน่ใจก็เลือกได้",
      answerYes: "ใช่",
      answerNo: "ไม่ใช่",
      answerUnsure: "ไม่แน่ใจ",
      submit: "ตรวจหลักฐาน",
      submitParent: "ตรวจเรื่องนี้",
      demoToggle: "ลองตัวอย่าง",
      steps: ["กำลังอ่านโพสต์", "กำลังค้นหาแหล่งทางการ", "กำลังสรุปผล"],
      stepsParent: ["กำลังอ่านเรื่องที่เล่า", "กำลังค้นหาทุนในแหล่งทางการ", "กำลังสรุปผล"],
      checking: "กำลังตรวจ…",
      done: "ตรวจเสร็จแล้ว",
      errEmpty: "กรุณาวางลิงก์หรือข้อความที่ต้องการตรวจ",
      errEmptyStory: "กรุณาเล่าสิ่งที่ลูกบอกก่อน",
      errNoFile: "กรุณาเลือกรูปหน้าจอก่อน",
      errRequest: "ตรวจไม่สำเร็จ",
      errNetwork: "เชื่อมต่อเซิร์ฟเวอร์ไม่ได้",
      eyebrowPost: "ผลตรวจโพสต์",
      eyebrowParent: "ผลตรวจสำหรับผู้ปกครอง",
      call1441: "โทร 1441 สายด่วนแจ้งกลโกงออนไลน์",
      whatNext: "ต้องทำอะไรต่อ",
      seeEvidence: "ดูหลักฐาน",
      reportTitle: "รายงานแหล่งทุนปลอม",
      reportSteps: [
        "กด \"คัดลอกข้อความแจ้งความ\" ด้านล่าง",
        "เปิดเว็บแจ้งความออนไลน์ แล้ววางข้อความในช่องรายละเอียดเหตุการณ์",
        "แนบรูปหน้าจอโพสต์ แชต เลขบัญชีปลายทาง และสลิป (ถ้ามี)",
      ],
      copyReport: "คัดลอกข้อความแจ้งความ",
      openPolice: "เปิดเว็บแจ้งความออนไลน์",
      copied: "คัดลอกแล้ว วางในช่องรายละเอียดของหน้าแจ้งความได้เลย",
      copyFailed: "คัดลอกไม่ได้ ให้เลือกข้อความเองจากกล่องนี้",
      reportNote: "แอปนี้ไม่ได้ส่งเรื่องให้ตำรวจ คุณต้องแจ้งความเองที่เว็บแจ้งความออนไลน์ หรือโทร 1441",
      secA: "ใครเป็นคนโพสต์",
      lblPosterName: "ชื่อผู้โพสต์ / เพจ",
      lblPosterDomain: "เว็บ / บัญชี",
      lblPosterType: "ประเภทผู้โพสต์",
      lblPosterAge: "เว็บนี้เปิดมานานแค่ไหน",
      lblPosterRep: "ผลตรวจชื่อเสียงลิงก์",
      secB: "เทียบกับหน้าเว็บทางการ",
      thField: "หัวข้อ",
      thPost: "โพสต์บอกว่า",
      thOfficial: "เว็บทางการบอกว่า",
      secC: "แหล่งข้อมูลอิสระที่ค้นเจอ",
      secCEmpty: "ไม่พบแหล่งข้อมูลอิสระ",
      secD: "สิ่งที่พบ และควรตรวจเอง",
      secE: "ตรวจยืนยันได้ที่ไหน",
      secENoLinks: "ไม่พบลิงก์เว็บทางการที่ยืนยันได้",
      prWhy: "ทำไมถึงได้ผลนี้",
      prSteps: "ทำตอนนี้",
      factScholarship: "ทุน / ผู้ให้ทุน",
      factAmount: "จำนวนเงิน",
      factActions: "สิ่งที่ถูกขอให้ทำ",
      none: "ไม่พบ",
      reportHeader: "ข้อความแจ้งความ (สร้างโดย StudySafe)",
    },
    en: {
      pageTitle: "StudySafe — Scholarship Evidence Checker",
      skip: "Skip to content",
      appSubtitle: "A research assistant, not a judge — check before you apply or pay.",
      langLabel: "Language",
      inputHeading: "Choose what to check",
      demoBanner: "Demo mode: using search results saved in advance, not a live search.",
      tabText: "Paste post text",
      tabUrl: "Paste link",
      tabScreenshot: "Screenshot",
      tabParent: "For parents",
      labelText: "Paste the scholarship post (from Facebook, LINE, TikTok or email)",
      labelUrl: "Link to the post or scholarship site",
      hintUrl: "The server opens the link for you, so you don't have to open an unknown link yourself.",
      labelFile: "Upload a screenshot of the post (PNG, JPG or WebP)",
      hintFile: "Images are not kept after the check. Cover names, phone numbers and ID numbers before uploading.",
      parentIntro: "For parents told \"your child won a scholarship, you must transfer money or show a statement\". Tell us what your child said, then answer 6 questions.",
      labelStory: "What did your child say?",
      storyPlaceholder: "e.g. My child says they won a Japan scholarship and we must transfer 300,000 baht into a guarantee account",
      checklistHint: "Answer what you know. \"Not sure\" is fine.",
      answerYes: "Yes",
      answerNo: "No",
      answerUnsure: "Not sure",
      submit: "Check evidence",
      submitParent: "Check this story",
      demoToggle: "Try an example",
      steps: ["Reading the post", "Searching official sources", "Summarising"],
      stepsParent: ["Reading the story", "Searching official sources", "Summarising"],
      checking: "Checking…",
      done: "Check finished",
      errEmpty: "Please enter a link or text to check.",
      errEmptyStory: "Please describe what your child said first.",
      errNoFile: "Please choose a screenshot first.",
      errRequest: "The check did not finish",
      errNetwork: "Could not reach the server",
      eyebrowPost: "Post check result",
      eyebrowParent: "Result for parents",
      call1441: "Call 1441 scam hotline",
      whatNext: "What to do next",
      seeEvidence: "See the evidence",
      reportTitle: "Report a fake scholarship",
      reportSteps: [
        "Press \"Copy police report text\" below.",
        "Open the online police report site and paste it into the incident details box.",
        "Attach screenshots of the post, the chat, the receiving account number and any transfer slip.",
      ],
      copyReport: "Copy police report text",
      openPolice: "Open online police report",
      copied: "Copied. Paste it into the details box on the police report page.",
      copyFailed: "Could not copy. Please select the text yourself.",
      reportNote: "This app does not send anything to the police. You must file the report yourself online or call 1441.",
      secA: "Who posted this",
      lblPosterName: "Poster / page name",
      lblPosterDomain: "Website / account",
      lblPosterType: "Poster type",
      lblPosterAge: "How long this website has existed",
      lblPosterRep: "Link reputation check",
      secB: "Compared with the official page",
      thField: "Field",
      thPost: "The post says",
      thOfficial: "The official page says",
      secC: "Independent sources found",
      secCEmpty: "No independent sources found.",
      secD: "What we found, and what to check yourself",
      secE: "Where to confirm",
      secENoLinks: "No verified official links found.",
      prWhy: "Why this result",
      prSteps: "Do this now",
      factScholarship: "Scholarship / provider",
      factAmount: "Amount",
      factActions: "What you are asked to do",
      none: "None found",
      reportHeader: "Police report text (made with StudySafe)",
    },
  };

  const STATUS_STYLE = {
    evidence_found: { icon: "✓", box: "border-emerald-700 bg-emerald-50 text-emerald-950" },
    not_enough_evidence: { icon: "?", box: "border-amber-700 bg-amber-50 text-amber-950" },
    warning_signs: { icon: "!", box: "border-orange-700 bg-orange-50 text-orange-950" },
    stop_transfer: { icon: "✋", box: "border-red-800 bg-red-50 text-red-950" },
  };
  const URGENT = new Set(["warning_signs", "stop_transfer"]);

  // id in the page -> key in I18N
  const STATIC_TEXT = {
    "skip-link": "skip",
    "app-subtitle": "appSubtitle",
    "lang-label": "langLabel",
    "input-heading": "inputHeading",
    "demo-banner": "demoBanner",
    "tab-text": "tabText",
    "tab-url": "tabUrl",
    "tab-screenshot": "tabScreenshot",
    "tab-parent": "tabParent",
    "label-text": "labelText",
    "label-url": "labelUrl",
    "hint-url": "hintUrl",
    "label-file": "labelFile",
    "hint-file": "hintFile",
    "parent-intro": "parentIntro",
    "label-story": "labelStory",
    "btn-demo-toggle": "demoToggle",
    "report-helper-title": "reportTitle",
    "btn-copy-report": "copyReport",
    "btn-open-police": "openPolice",
    "report-helper-note": "reportNote",
    "sec-a-title": "secA",
    "sec-b-title": "secB",
    "sec-c-title": "secC",
    "sec-d-title": "secD",
    "sec-e-title": "secE",
    "lbl-poster-name": "lblPosterName",
    "lbl-poster-domain": "lblPosterDomain",
    "lbl-poster-type": "lblPosterType",
    "lbl-poster-age": "lblPosterAge",
    "lbl-poster-rep": "lblPosterRep",
    "th-field": "thField",
    "th-post": "thPost",
    "th-official": "thOfficial",
    "pr-why-title": "prWhy",
    "pr-steps-title": "prSteps",
  };

  const el = (id) => document.getElementById(id);
  const t = () => I18N[uiLang];
  const reducedMotion = () => window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const scrollBehavior = () => (reducedMotion() ? "auto" : "smooth");

  function setText(id, value) {
    const node = el(id);
    if (node) node.textContent = value;
  }

  // ---------- Language ----------
  function applyLanguage(lang) {
    uiLang = lang;
    const s = t();
    document.documentElement.lang = lang;
    document.title = s.pageTitle;
    Object.entries(STATIC_TEXT).forEach(([id, key]) => setText(id, s[key]));
    el("input-story").placeholder = s.storyPlaceholder;

    const stepsList = el("report-helper-steps");
    stepsList.innerHTML = "";
    s.reportSteps.forEach((step) => addLi(stepsList, step));

    ["th", "en"].forEach((code) => {
      const btn = el(`btn-lang-${code}`);
      const on = code === lang;
      btn.setAttribute("aria-pressed", on ? "true" : "false");
      btn.className =
        "lang-btn min-h-11 min-w-11 px-3 text-sm font-medium rounded-md " +
        (on ? "bg-[#4A3F35] text-[#FFFDF9]" : "text-[#3E352E] hover:bg-[#EDE4D7]");
    });

    updateSubmitLabel();
    renderChecklist();
    renderDemoMenu();
  }

  function updateSubmitLabel() {
    setText("btn-submit", activeTab === "parent" ? t().submitParent : t().submit);
  }

  // ---------- Tabs (ARIA tabs pattern, arrow keys move between tabs) ----------
  function switchTab(tab, focus = false) {
    activeTab = tab;
    TABS.forEach((name) => {
      const btn = el(`tab-${name}`);
      const on = name === tab;
      btn.setAttribute("aria-selected", on ? "true" : "false");
      btn.tabIndex = on ? 0 : -1;
      btn.className =
        "tab-btn min-h-11 px-2 text-sm font-medium rounded-md " +
        (on ? "bg-[#FFFDF9] text-[#2C2520] shadow-sm ring-1 ring-[#8C7B6B]" : "text-[#3E352E] hover:bg-[#EDE4D7]");
      el(`panel-${name}`).classList.toggle("hidden", !on);
      if (on && focus) btn.focus();
    });
    updateSubmitLabel();
    hideError();
  }

  function onTabKey(e) {
    const idx = TABS.indexOf(activeTab);
    const moves = {
      ArrowRight: TABS[(idx + 1) % TABS.length],
      ArrowLeft: TABS[(idx - 1 + TABS.length) % TABS.length],
      Home: TABS[0],
      End: TABS[TABS.length - 1],
    };
    if (moves[e.key]) {
      e.preventDefault();
      switchTab(moves[e.key], true);
    }
  }

  // ---------- Parent checklist ----------
  function renderChecklist() {
    const wrap = el("parent-checklist");
    const items = checklist[uiLang] || [];
    wrap.innerHTML = "";
    if (!items.length) return;
    const hint = document.createElement("p");
    hint.className = "text-sm text-[#6B5E53]";
    hint.textContent = t().checklistHint;
    wrap.appendChild(hint);
    items.forEach((item, i) => {
      const fs = document.createElement("fieldset");
      fs.className = "rounded-lg border border-[#DDD3C5] p-3 space-y-2";
      const lg = document.createElement("legend");
      lg.className = "px-1 text-base font-medium text-[#2C2520]";
      lg.textContent = `${i + 1}. ${item.question}`;
      fs.appendChild(lg);
      const row = document.createElement("div");
      row.className = "flex flex-wrap gap-2";
      [
        ["yes", t().answerYes],
        ["no", t().answerNo],
        ["unsure", t().answerUnsure],
      ].forEach(([val, label]) => {
        const id = `ans-${item.id}-${val}`;
        const lab = document.createElement("label");
        lab.htmlFor = id;
        lab.className =
          "inline-flex items-center gap-2 min-h-11 px-3 rounded-lg border border-[#8C7B6B] bg-[#FFFDF9] cursor-pointer has-[:checked]:bg-[#4A3F35] has-[:checked]:text-[#FFFDF9] has-[:focus-visible]:outline-2 has-[:focus-visible]:outline-[#4A3F35]";
        const input = document.createElement("input");
        input.type = "radio";
        input.name = `ans-${item.id}`;
        input.id = id;
        input.value = val;
        input.className = "size-4 accent-[#4A3F35]";
        input.checked = parentAnswers[item.id] === val;
        input.addEventListener("change", () => {
          parentAnswers[item.id] = val;
        });
        lab.appendChild(input);
        lab.appendChild(document.createTextNode(label));
        row.appendChild(lab);
      });
      fs.appendChild(row);
      wrap.appendChild(fs);
    });
  }

  // ---------- Demo menu ----------
  function renderDemoMenu() {
    const menu = el("demo-menu");
    menu.innerHTML = "";
    demosData.forEach((demo, i) => {
      const b = document.createElement("button");
      b.type = "button";
      b.className = "min-h-11 px-3 text-sm font-medium rounded-lg border border-[#8C7B6B] bg-[#F5EFE6] hover:bg-[#EDE4D7] text-[#2C2520]";
      b.textContent = uiLang === "en" ? demo.label_en : demo.label_th;
      b.title = uiLang === "en" ? demo.description_en : demo.description_th;
      b.addEventListener("click", () => runDemo(i));
      menu.appendChild(b);
    });
  }

  function runDemo(index) {
    const demo = demosData[index];
    if (!demo) return;
    if (demo.input_type === "parent") {
      switchTab("parent");
      el("input-story").value = uiLang === "en" ? demo.content_en : demo.content_th;
      Object.keys(parentAnswers).forEach((k) => delete parentAnswers[k]);
      Object.assign(parentAnswers, demo.answers || {});
      renderChecklist();
      el("input-story").focus();
    } else if (demo.input_type === "url") {
      switchTab("url");
      el("input-url").value = demo.url || "";
      el("input-url").focus();
    } else {
      switchTab("text");
      el("input-text").value = uiLang === "en" ? demo.content_en : demo.content_th;
      el("input-text").focus();
    }
  }

  // ---------- Errors and progress ----------
  function showError(msg) {
    const box = el("error-box");
    box.textContent = msg;
    box.classList.remove("hidden");
  }
  function hideError() {
    el("error-box").classList.add("hidden");
  }

  // Named steps instead of a fake percentage. The status line is aria-live, so screen readers
  // hear "checking" and "finished".
  let progressTimer = null;
  function startProgress() {
    const list = el("progress-steps");
    const steps = activeTab === "parent" ? t().stepsParent : t().steps;
    list.innerHTML = "";
    steps.forEach((label) => addLi(list, label));
    list.classList.remove("hidden");
    el("status-msg").textContent = t().checking;
    let idx = 0;
    const mark = () => {
      [...list.children].forEach((li, i) => {
        li.className =
          "pl-6 relative before:absolute before:left-0 " +
          (i < idx
            ? "before:content-['✓'] text-[#2C2520]"
            : i === idx
              ? "before:content-['●'] font-semibold text-[#2C2520]"
              : "before:content-['○']");
      });
    };
    mark();
    if (progressTimer) clearInterval(progressTimer);
    progressTimer = setInterval(() => {
      if (idx < steps.length - 1) {
        idx += 1;
        mark();
      }
    }, 1200);
  }
  function stopProgress(ok) {
    if (progressTimer) clearInterval(progressTimer);
    progressTimer = null;
    el("progress-steps").classList.add("hidden");
    el("status-msg").textContent = ok ? t().done : "";
  }

  // ---------- Result card ----------
  function showResultCard({ status, label, reason, meta, eyebrow, detailsTarget, lang }) {
    const s = I18N[lang] || t();
    const card = el("result-card");
    const style = STATUS_STYLE[status] || STATUS_STYLE.not_enough_evidence;
    card.className = `rounded-xl border-2 p-4 sm:p-5 space-y-3 ${style.box}`;
    setText("result-icon", style.icon);
    setText("result-eyebrow", eyebrow);
    setText("result-heading", label);
    setText("result-reason", reason);
    setText("result-meta", meta || "");

    const call = el("btn-call-1441");
    call.textContent = `☎ ${s.call1441}`;
    call.classList.toggle("hidden", !URGENT.has(status));

    const actions = el("result-actions");
    actions.innerHTML = "";
    const next = document.createElement("a");
    next.href = `#${detailsTarget}`;
    next.className = "inline-flex items-center min-h-11 px-4 rounded-lg border-2 border-current text-base font-semibold";
    next.textContent = status === "evidence_found" ? s.seeEvidence : s.whatNext;
    next.addEventListener("click", (e) => {
      e.preventDefault();
      const target = el(detailsTarget);
      target.scrollIntoView({ behavior: scrollBehavior(), block: "start" });
      const h = target.querySelector("h3");
      if (h) {
        h.tabIndex = -1;
        h.focus({ preventScroll: true });
      }
    });
    actions.appendChild(next);

    el("report-helper").classList.toggle("hidden", !URGENT.has(status));
    setText("copy-status", "");

    card.classList.remove("hidden");
    card.scrollIntoView({ behavior: scrollBehavior(), block: "start" });
    el("result-heading").focus({ preventScroll: true });
  }

  function clearList(id) {
    const node = el(id);
    node.innerHTML = "";
    return node;
  }
  function addLi(list, text) {
    const li = document.createElement("li");
    li.textContent = text;
    list.appendChild(li);
  }
  function link(url, text, cls) {
    const a = document.createElement("a");
    a.href = url;
    a.target = "_blank";
    a.rel = "noopener noreferrer";
    a.className = cls || "text-[#7C5C3E] underline font-medium break-all";
    a.textContent = text;
    return a;
  }
  function emptyNote(container, text) {
    const p = document.createElement("p");
    p.className = "text-[#6B5E53]";
    p.textContent = text;
    container.appendChild(p);
  }

  function renderPostReport(data) {
    const s = I18N[data.report_lang] || t();
    el("parent-report").classList.add("hidden");
    el("report-container").classList.remove("hidden");

    // What we found
    const dList = clearList("sec-d-list");
    data.section_d.forEach((obs) => addLi(dList, obs));

    // Official page comparison
    const bLink = el("sec-b-link");
    el("sec-b-note").textContent = data.section_b.note || "";
    if (data.section_b.found && data.section_b.url) {
      bLink.href = data.section_b.url;
      bLink.textContent = data.section_b.url;
      bLink.classList.remove("hidden");
    } else {
      bLink.classList.add("hidden");
    }
    const tbody = clearList("sec-b-tbody");
    const rows = (data.section_b.found && data.section_b.comparison_rows) || [];
    el("sec-b-table-wrap").classList.toggle("hidden", rows.length === 0);
    rows.forEach((row) => {
      const tr = document.createElement("tr");
      [row.field, row.post_says, row.official_says].forEach((v, i) => {
        const cell = document.createElement(i === 0 ? "th" : "td");
        if (i === 0) cell.scope = "row";
        cell.className = "py-2 px-3 align-top text-left " + (i === 0 ? "font-medium" : "");
        cell.textContent = v;
        tr.appendChild(cell);
      });
      tbody.appendChild(tr);
    });

    // Where to confirm
    const eLinks = clearList("sec-e-links");
    const links = data.section_e.official_links || [];
    if (links.length === 0) emptyNote(eLinks, s.secENoLinks);
    links.forEach((lnk) => {
      const div = document.createElement("div");
      div.appendChild(link(lnk.url, `${lnk.label} — ${lnk.url}`));
      eLinks.appendChild(div);
    });
    const eGuide = clearList("sec-e-guidance");
    (data.section_e.guidance || []).forEach((g) => addLi(eGuide, g));
    setText("aoc-title", data.section_e.aoc_1441.title);
    setText("aoc-msg", data.section_e.aoc_1441.message);

    // Who posted
    setText("val-poster-name", data.section_a.name);
    setText("val-poster-domain", data.section_a.domain_or_account);
    setText("val-poster-type", data.section_a.poster_type_label);
    setText("val-poster-age", data.section_a.age_info);
    setText("val-poster-rep", data.section_a.reputation_status);
    // Without a reputation service configured, the row only says "API key not configured": hide it.
    el("row-poster-rep").classList.toggle("hidden", /api key/i.test(data.section_a.reputation_status));

    // Independent sources
    const cList = clearList("sec-c-list");
    if (!data.section_c || data.section_c.length === 0) emptyNote(cList, s.secCEmpty);
    (data.section_c || []).forEach((item) => {
      const card = document.createElement("div");
      card.className = "p-3 rounded-lg border border-[#E8E0D5] bg-[#F5EFE6] space-y-1";
      const top = document.createElement("div");
      top.className = "flex flex-wrap items-center justify-between gap-2";
      top.appendChild(link(item.url, item.title, "font-medium text-[#7C5C3E] underline"));
      const badge = document.createElement("span");
      badge.className = "px-2 py-0.5 text-sm font-medium rounded bg-[#E8E0D5] text-[#2C2520]";
      badge.textContent = item.source_type_label || item.source_type;
      top.appendChild(badge);
      card.appendChild(top);
      if (item.snippet) {
        const snip = document.createElement("p");
        snip.className = "text-sm text-[#3E352E]";
        snip.textContent = item.snippet;
        card.appendChild(snip);
      }
      cList.appendChild(card);
    });
    setText("rpt-footer", data.footer_disclaimer);

    showResultCard({
      status: data.header.overall_status,
      label: data.header.overall_status_label,
      reason: data.header.overall_status_reason,
      meta: `${data.header.scholarship_name} · ${data.header.coverage_text} · ${data.header.date_checked}`,
      eyebrow: s.eyebrowPost,
      detailsTarget: "report-container",
      lang: data.report_lang,
    });
  }

  function renderParentReport(data) {
    const s = I18N[data.report_lang] || t();
    el("report-container").classList.add("hidden");
    el("parent-report").classList.remove("hidden");

    const reasons = clearList("pr-reasons");
    data.reasons.forEach((r) => addLi(reasons, r));

    const facts = clearList("pr-facts");
    [
      [s.factScholarship, data.facts.scholarship_name],
      [s.factAmount, data.facts.amount],
      [s.factActions, data.facts.requested_action_labels.join(", ") || s.none],
    ].forEach(([k, v]) => {
      const div = document.createElement("div");
      div.className = "bg-[#F5EFE6] rounded-lg p-3";
      const dt = document.createElement("dt");
      dt.className = "text-sm text-[#6B5E53]";
      dt.textContent = k;
      const dd = document.createElement("dd");
      dd.className = "font-medium text-base mt-0.5";
      dd.textContent = v;
      div.appendChild(dt);
      div.appendChild(dd);
      facts.appendChild(div);
    });

    const steps = clearList("pr-steps");
    data.next_steps.forEach((st) => addLi(steps, st));
    const hot = clearList("pr-hotlines");
    data.hotlines.forEach((h) => {
      const a = document.createElement("a");
      a.href = h.tel;
      a.className = "inline-flex items-center min-h-11 px-4 rounded-lg bg-[#4A3F35] text-[#FFFDF9] text-base font-semibold";
      a.textContent = `☎ ${h.label}`;
      hot.appendChild(a);
    });
    setText("pr-footer", data.footer_disclaimer);

    showResultCard({
      status: data.outcome,
      label: data.outcome_label,
      reason: data.outcome_reason,
      meta: data.date_checked,
      eyebrow: s.eyebrowParent,
      detailsTarget: "parent-report",
      lang: data.report_lang,
    });
  }

  // ---------- report.txt (WP9 short form: built in the browser, nothing stored on the server) ----------
  function bangkokNow(th) {
    const d = new Date(Date.now() + 7 * 3600 * 1000);
    return d.toISOString().slice(0, 16).replace("T", " ") + (th ? " (เวลาไทย)" : " (Bangkok time)");
  }

  function buildReportText() {
    if (!lastResult) return "";
    const d = lastResult.data;
    const th = d.report_lang === "th";
    const L = I18N[d.report_lang];
    const lines = [L.reportHeader, (th ? "เวลาที่ตรวจ: " : "Checked at: ") + bangkokNow(th), ""];
    if (lastResult.kind === "parent") {
      lines.push(
        th
          ? "เหตุการณ์: มีผู้ติดต่อบุตรของข้าพเจ้าอ้างเรื่องทุนการศึกษา และให้ครอบครัวโอนเงินหรือแสดงเงินในบัญชี"
          : "Incident: someone contacted my child about a scholarship and asked the family to transfer or show money.",
      );
      lines.push((th ? "สิ่งที่ลูกเล่า: " : "What my child said: ") + lastResult.input.story);
      lines.push((th ? "จำนวนเงินที่ถูกขอ: " : "Amount asked: ") + d.facts.amount);
      lines.push((th ? "สิ่งที่ถูกขอให้ทำ: " : "Asked to: ") + (d.facts.requested_action_labels.join(", ") || "-"));
      const yes = d.checklist.filter((c) => c.answer === "yes").map((c) => "- " + c.question);
      if (yes.length) lines.push(th ? "สัญญาณที่พบ:" : "Signs seen:", ...yes);
      lines.push((th ? "ผลตรวจของ StudySafe: " : "StudySafe result: ") + d.outcome_label);
    } else {
      lines.push(th ? "เหตุการณ์: พบโพสต์ประกาศทุนการศึกษาที่มีสัญญาณหลอกลวง" : "Incident: a scholarship post with scam warning signs.");
      lines.push((th ? "ชื่อทุนในโพสต์: " : "Scholarship named in post: ") + d.header.scholarship_name);
      lines.push((th ? "ผู้โพสต์: " : "Posted by: ") + d.header.poster_display);
      lines.push((th ? "สิ่งที่ตรวจ: " : "Checked: ") + d.header.input_checked);
      const apply = (d.extraction_summary.apply_domains || []).join(", ");
      if (apply) lines.push((th ? "เว็บที่โพสต์ให้ไปสมัคร: " : "Apply sites in post: ") + apply);
      const urls = (d.extraction_summary.urls_mentioned || []).join(" ");
      if (urls) lines.push((th ? "ลิงก์ทั้งหมดในโพสต์: " : "All links in post: ") + urls);
      if (d.extraction_summary.poster_handle) lines.push((th ? "บัญชีที่ให้ติดต่อ: " : "Contact account: ") + d.extraction_summary.poster_handle);
      lines.push((th ? "ผลตรวจของ StudySafe: " : "StudySafe result: ") + d.header.overall_status_label);
      lines.push(th ? "สิ่งที่พบ:" : "Findings:");
      d.section_d.forEach((o) => lines.push("- " + o));
      if (d.section_b.found && d.section_b.url) lines.push((th ? "เว็บทางการที่ควรเป็น: " : "Official site should be: ") + d.section_b.url);
    }
    lines.push(
      "",
      th
        ? "หลักฐานที่แนบ: ภาพหน้าจอโพสต์หรือโปรไฟล์ผู้โพสต์, ภาพแชต, เลขบัญชีปลายทาง, สลิปโอนเงิน (ถ้ามี)"
        : "Evidence attached: screenshots of the post or profile, the chat, the receiving account number, transfer slip (if any).",
    );
    return lines.join("\n");
  }

  async function copyReport() {
    const text = buildReportText();
    try {
      await navigator.clipboard.writeText(text);
      setText("copy-status", t().copied);
    } catch (_) {
      const status = el("copy-status");
      status.textContent = t().copyFailed;
      const ta = document.createElement("textarea");
      ta.value = text;
      ta.rows = 8;
      ta.readOnly = true;
      ta.className = "w-full rounded border border-[#8C7B6B] p-2 text-sm mt-2";
      status.appendChild(ta);
      ta.select();
    }
  }

  // ---------- Submit ----------
  async function submitCheck(e) {
    if (e) e.preventDefault();
    hideError();
    const s = t();
    const btn = el("btn-submit");
    const tab = activeTab;
    let ok = false;
    let resp;
    let input = {};

    if (tab === "parent" && !el("input-story").value.trim()) return showError(s.errEmptyStory);
    if (tab === "screenshot" && !(el("input-file").files || []).length) return showError(s.errNoFile);
    if ((tab === "url" || tab === "text") && !el(`input-${tab}`).value.trim()) return showError(s.errEmpty);

    btn.disabled = true;
    startProgress();
    try {
      if (tab === "parent") {
        input = { story: el("input-story").value.trim(), answers: { ...parentAnswers } };
        resp = await fetch("/api/parent-check", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ ...input, lang: uiLang }),
        });
      } else if (tab === "screenshot") {
        const fd = new FormData();
        fd.append("file", el("input-file").files[0]);
        fd.append("lang", uiLang);
        resp = await fetch("/api/check/upload", { method: "POST", body: fd });
      } else {
        const content = el(`input-${tab}`).value.trim();
        input = { content };
        resp = await fetch("/api/check", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ input_type: tab, content, lang: uiLang }),
        });
      }

      const payload = await resp.json();
      if (!resp.ok) {
        const detail = payload?.detail?.message || payload?.detail;
        showError(`${s.errRequest}${typeof detail === "string" ? `: ${detail}` : ""}`);
        return;
      }
      ok = true;
      stopProgress(true);
      if (tab === "parent") {
        lastResult = { kind: "parent", data: payload, input };
        renderParentReport(payload);
      } else {
        lastResult = { kind: "post", data: payload, input };
        renderPostReport(payload);
      }
    } catch (err) {
      showError(`${s.errNetwork} (${err.message})`);
    } finally {
      if (!ok) stopProgress(false);
      btn.disabled = false;
    }
  }

  // ---------- Boot ----------
  async function loadJSON(url) {
    try {
      const r = await fetch(url);
      return r.ok ? await r.json() : null;
    } catch (_) {
      return null;
    }
  }

  async function boot() {
    el("btn-lang-th").addEventListener("click", () => applyLanguage("th"));
    el("btn-lang-en").addEventListener("click", () => applyLanguage("en"));
    TABS.forEach((name) => {
      el(`tab-${name}`).addEventListener("click", () => switchTab(name));
      el(`tab-${name}`).addEventListener("keydown", onTabKey);
    });
    el("check-form").addEventListener("submit", submitCheck);
    el("btn-copy-report").addEventListener("click", copyReport);
    el("btn-open-police").href = POLICE_URL;
    el("btn-demo-toggle").addEventListener("click", () => {
      const menu = el("demo-menu");
      const open = menu.classList.toggle("hidden") === false;
      el("btn-demo-toggle").setAttribute("aria-expanded", open ? "true" : "false");
    });

    switchTab("text");
    applyLanguage(uiLang);

    const [cfg, demos, clTh, clEn] = await Promise.all([
      loadJSON("/api/config"),
      loadJSON("/api/demos"),
      loadJSON("/api/parent-checklist?lang=th"),
      loadJSON("/api/parent-checklist?lang=en"),
    ]);
    demoMode = !!(cfg && cfg.demo_mode);
    el("demo-banner").classList.toggle("hidden", !demoMode);
    demosData = (demos && demos.demos) || [];
    checklist = { th: (clTh && clTh.items) || [], en: (clEn && clEn.items) || [] };
    applyLanguage(uiLang);
  }

  boot();
})();
