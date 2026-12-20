(() => {
  const TABS = ["text", "url", "screenshot"];

  let uiLang = (navigator.language || "").toLowerCase().startsWith("en") ? "en" : "th";
  let activeTab = "text";
  let demosData = [];
  let demoMode = false;
  let checkRequestController = null;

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
      labelText: "วางข้อความโพสต์ทุน (จาก Facebook, LINE, TikTok หรืออีเมล)",
      labelUrl: "ลิงก์ของโพสต์หรือเว็บทุน",
      hintUrl: "เซิร์ฟเวอร์จะเปิดลิงก์ให้ คุณไม่ต้องกดเปิดลิงก์ที่ไม่รู้จักเอง",
      labelFile: "อัปโหลดรูปหน้าจอโพสต์ (PNG, JPG หรือ WebP)",
      hintFile: "ไม่เก็บรูปหลังตรวจเสร็จ ควรปิดชื่อ เบอร์โทร และเลขบัตรก่อนอัปโหลด",
      dropzonePrompt: "เลือกไฟล์ ลากมาวางที่นี่ หรือกด Ctrl+V / ⌘V เพื่อวางภาพหน้าจอ",
      clearFile: "ล้างภาพ",
      reportButton: "รายงานผล / ส่งหลักฐาน",
      applicationTitle: "ช่องทางสมัครจากโพสต์",
      sourceImageTitle: "ภาพจากหน้าเว็บไซต์ทุนที่ยืนยันโดเมนแล้ว",
      sourceImageNote: "ใช้เพื่อประกอบบริบทเท่านั้น ไม่ได้ยืนยันข้อเสนอทุนนี้",
      sourceImageLink: "ดูหน้าแหล่งข้อมูล",
      submit: "ตรวจหลักฐาน",
      demoToggle: "ลองตัวอย่าง",
      steps: ["กำลังอ่านโพสต์", "กำลังค้นหาแหล่งทางการ", "กำลังสรุปผล"],
      checking: "กำลังตรวจ…",
      done: "ตรวจเสร็จแล้ว",
      errEmpty: "กรุณาวางลิงก์หรือข้อความที่ต้องการตรวจ",
      errNoFile: "กรุณาเลือกรูปหน้าจอก่อน",
      errRequest: "ตรวจไม่สำเร็จ",
      errUrlFetch: "เปิดลิงก์นี้ไม่ได้ เช่น โพสต์ Facebook ที่ต้องล็อกอิน หรือเว็บที่ไม่มีอยู่จริง ให้คัดลอกข้อความโพสต์มาวางในแท็บ \"วางข้อความโพสต์\" หรือแนบรูปหน้าจอแทน",
      errNetwork: "เชื่อมต่อเซิร์ฟเวอร์ไม่ได้",
      eyebrowPost: "ผลตรวจโพสต์",
      call1441: "โทร 1441 สายด่วนแจ้งกลโกงออนไลน์",
      whatNext: "ต้องทำอะไรต่อ",
      seeEvidence: "ดูหลักฐาน",
      officialSourceButton: "เปิดหน้าเว็บทุนทางการ",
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
      labelText: "Paste the scholarship post (from Facebook, LINE, TikTok or email)",
      labelUrl: "Link to the post or scholarship site",
      hintUrl: "The server opens the link for you, so you don't have to open an unknown link yourself.",
      labelFile: "Upload a screenshot of the post (PNG, JPG or WebP)",
      hintFile: "Images are not kept after the check. Cover names, phone numbers and ID numbers before uploading.",
      dropzonePrompt: "Choose an image, drop it here, or press Ctrl+V / ⌘V to paste a screenshot.",
      clearFile: "Clear image",
      reportButton: "Report this result / submit evidence",
      applicationTitle: "Application links from the post",
      sourceImageTitle: "Image from the verified official scholarship page",
      sourceImageNote: "Context only; this image does not verify the scholarship offer.",
      sourceImageLink: "View source page",
      submit: "Check evidence",
      demoToggle: "Try an example",
      steps: ["Reading the post", "Searching official sources", "Summarising"],
      checking: "Checking…",
      done: "Check finished",
      errEmpty: "Please enter a link or text to check.",
      errNoFile: "Please choose a screenshot first.",
      errRequest: "The check did not finish",
      errUrlFetch: "We could not open this link (for example a Facebook post that needs a login, or a site that does not exist). Copy the post's text into \"Paste post text\", or attach a screenshot instead.",
      errNetwork: "Could not reach the server",
      eyebrowPost: "Post check result",
      call1441: "Call 1441 scam hotline",
      whatNext: "What to do next",
      seeEvidence: "See the evidence",
      officialSourceButton: "Open official scholarship page",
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
    },
  };

  const STATUS_STYLE = {
    evidence_found: { icon: "✓", box: "border-emerald-700 bg-emerald-50 text-emerald-950" },
    not_enough_evidence: { icon: "?", box: "border-amber-700 bg-amber-50 text-amber-950" },
    warning_signs: { icon: "!", box: "border-orange-700 bg-orange-50 text-orange-950" },
  };
  const URGENT = new Set(["warning_signs"]);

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
    "label-text": "labelText",
    "label-url": "labelUrl",
    "hint-url": "hintUrl",
    "label-file": "labelFile",
    "hint-file": "hintFile",
    "dropzone-prompt": "dropzonePrompt",
    "btn-clear-screenshot": "clearFile",
    "btn-demo-toggle": "demoToggle",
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
    "report-top-button": "reportButton",
    "application-title": "applicationTitle",
    "source-image-title": "sourceImageTitle",
    "source-image-note": "sourceImageNote",
    "source-image-link": "sourceImageLink",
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
    const reportHref = `/report?lang=${lang}`;
    el("report-top-button").href = reportHref;

    ["th", "en"].forEach((code) => {
      const btn = el(`btn-lang-${code}`);
      const on = code === lang;
      btn.setAttribute("aria-pressed", on ? "true" : "false");
      btn.className =
        "lang-btn min-h-11 min-w-11 px-3 text-sm font-medium rounded-md " +
        (on ? "bg-[#233D91] text-[#FFFFFF]" : "text-[#1F2D5C] hover:bg-[#E1E8F7]");
    });

    updateSubmitLabel();
    renderDemoMenu();
  }

  function updateSubmitLabel() {
    setText("btn-submit", t().submit);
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
        (on ? "bg-[#FFFFFF] text-[#14213D] shadow-sm ring-1 ring-[#6B79A8]" : "text-[#1F2D5C] hover:bg-[#E1E8F7]");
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

  // ---------- Demo menu ----------
  function renderDemoMenu() {
    const menu = el("demo-menu");
    menu.innerHTML = "";
    demosData.forEach((demo, i) => {
      const b = document.createElement("button");
      b.type = "button";
      b.className = "min-h-11 px-4 text-sm font-medium rounded-full border border-[#6B79A8] bg-[#EEF2FB] hover:bg-[#E1E8F7] text-[#14213D]";
      b.textContent = uiLang === "en" ? demo.label_en : demo.label_th;
      b.title = uiLang === "en" ? demo.description_en : demo.description_th;
      b.addEventListener("click", () => runDemo(i));
      menu.appendChild(b);
    });
  }

  function runDemo(index) {
    const demo = demosData[index];
    if (!demo) return;
    if (checkRequestController) {
      checkRequestController.abort();
      checkRequestController = null;
    }
    el("btn-submit").disabled = false;
    stopProgress(false);
    hideError();
    el("result-card").classList.add("hidden");
    el("result-actions").replaceChildren();
    el("report-container").classList.add("hidden");
    el("source-image-card").classList.add("hidden");
    el("source-image").src = "";
    el("source-image-link").href = "#";
    el("report-top-button").href = "/report";
    el("input-text").value = "";
    el("input-url").value = "";
    clearScreenshotFile();
    el("demo-menu").classList.add("hidden");
    el("btn-demo-toggle").setAttribute("aria-expanded", "false");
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
    const steps = t().steps;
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
            ? "before:content-['✓'] text-[#14213D]"
            : i === idx
              ? "before:content-['●'] font-semibold text-[#14213D]"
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

  let previewObjectUrl = null;
  function setScreenshotFile(file) {
    if (!file || !file.type.startsWith("image/")) {
      showError(t().errNoFile);
      return;
    }
    if (previewObjectUrl) URL.revokeObjectURL(previewObjectUrl);
    previewObjectUrl = URL.createObjectURL(file);
    el("screenshot-preview-img").src = previewObjectUrl;
    el("screenshot-preview-name").textContent = file.name || "pasted-screenshot.png";
    el("screenshot-preview-meta").textContent = `${(file.size / 1024).toFixed(0)} KB`;
    el("screenshot-preview-wrap").classList.remove("hidden");
    el("screenshot-preview-wrap").classList.add("flex");
    hideError();
  }
  function clearScreenshotFile() {
    if (previewObjectUrl) URL.revokeObjectURL(previewObjectUrl);
    previewObjectUrl = null;
    el("input-file").value = "";
    el("screenshot-preview-img").src = "";
    el("screenshot-preview-name").textContent = "";
    el("screenshot-preview-meta").textContent = "";
    el("screenshot-preview-wrap").classList.add("hidden");
    el("screenshot-preview-wrap").classList.remove("flex");
  }
  function setupScreenshotInput() {
    const input = el("input-file");
    const dropzone = el("screenshot-dropzone");
    input.addEventListener("change", () => {
      const file = input.files && input.files[0];
      if (file) setScreenshotFile(file);
      else clearScreenshotFile();
    });
    el("btn-clear-screenshot").addEventListener("click", clearScreenshotFile);
    dropzone.addEventListener("dragover", (event) => {
      event.preventDefault();
      dropzone.classList.add("border-[#233D91]", "bg-[#EEF2FB]");
    });
    ["dragleave", "drop"].forEach((name) => dropzone.addEventListener(name, (event) => {
      if (name === "drop") {
        event.preventDefault();
        const file = event.dataTransfer && event.dataTransfer.files[0];
        if (file) {
          const transfer = new DataTransfer();
          transfer.items.add(file);
          input.files = transfer.files;
          setScreenshotFile(file);
        }
      }
      dropzone.classList.remove("border-[#233D91]", "bg-[#EEF2FB]");
    }));
    document.addEventListener("paste", (event) => {
      const image = [...(event.clipboardData?.items || [])].find((item) => item.type.startsWith("image/"));
      if (!image) return;
      const file = image.getAsFile();
      if (!file) return;
      const named = new File([file], `pasted-screenshot.${(file.type.split("/")[1] || "png").split(";")[0]}`, { type: file.type });
      const transfer = new DataTransfer();
      transfer.items.add(named);
      input.files = transfer.files;
      switchTab("screenshot");
      setScreenshotFile(named);
    });
  }

  // ---------- Result card ----------
  function showResultCard({ status, label, reason, meta, eyebrow, detailsTarget, officialUrl, lang }) {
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

    if (officialUrl) {
      const officialLink = document.createElement("a");
      officialLink.href = officialUrl;
      officialLink.target = "_blank";
      officialLink.rel = "noopener noreferrer";
      officialLink.className = "inline-flex items-center justify-center min-h-11 px-4 rounded-lg bg-[#D4AF37] text-[#14213D] hover:bg-[#C5A12F] font-semibold focus:outline-2 focus:outline-offset-2 focus:outline-[#14213D]";
      officialLink.textContent = s.officialSourceButton;
      actions.appendChild(officialLink);
    }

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
    a.className = cls || "text-[#233D91] underline font-medium break-all";
    a.textContent = text;
    return a;
  }
  function emptyNote(container, text) {
    const p = document.createElement("p");
    p.className = "text-[#4A5578]";
    p.textContent = text;
    container.appendChild(p);
  }

  function renderPostReport(data) {
    const s = I18N[data.report_lang] || t();
    el("report-container").classList.remove("hidden");

    const sourceImage = data.section_e.source_image;
    const imageCard = el("source-image-card");
    const image = el("source-image");
    image.classList.add("hidden");
    imageCard.classList.add("hidden");
    if (sourceImage && sourceImage.image_url && sourceImage.source_url) {
      const imageParams = new URLSearchParams({
        image_url: sourceImage.image_url,
        source_url: sourceImage.source_url,
      });
      image.src = `/api/source-image?${imageParams.toString()}`;
      image.alt = sourceImage.alt || s.sourceImageTitle;
      image.onload = () => {
        image.classList.remove("hidden");
        imageCard.classList.remove("hidden");
      };
      image.onerror = () => imageCard.classList.add("hidden");
      el("source-image-link").href = sourceImage.source_url;
    } else {
      image.src = "";
      imageCard.classList.add("hidden");
    }

    const appLinks = el("application-links");
    appLinks.innerHTML = "";
    // Links pasted in the post are offered only when independent evidence was found.
    // A link from a risky or unconfirmed post must never be one click away.
    const applications =
      data.header.overall_status === "evidence_found" ? data.section_e.application_links || [] : [];
    el("application-actions").classList.toggle("hidden", applications.length === 0);
    applications.forEach((item) => appLinks.appendChild(link(item.url, item.label || item.url, "inline-flex min-h-11 items-center rounded-lg border border-[#6B79A8] px-4 text-sm font-medium text-[#233D91] underline")));
    const evidenceQuery = new URLSearchParams({
      lang: data.report_lang,
      scholarship: data.header.scholarship_name || "",
      source_url: data.section_b.url || "",
    });
    el("report-top-button").href = `/report?${evidenceQuery.toString()}`;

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
      card.className = "p-3 rounded-lg border border-[#DCE3F2] bg-[#EEF2FB] space-y-1";
      const top = document.createElement("div");
      top.className = "flex flex-wrap items-center justify-between gap-2";
      top.appendChild(link(item.url, item.title, "font-medium text-[#233D91] underline"));
      const badge = document.createElement("span");
      badge.className = "px-2 py-0.5 text-sm font-medium rounded bg-[#DCE3F2] text-[#14213D]";
      badge.textContent = item.source_type_label || item.source_type;
      top.appendChild(badge);
      card.appendChild(top);
      if (item.snippet) {
        const snip = document.createElement("p");
        snip.className = "text-sm text-[#1F2D5C]";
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
      officialUrl: data.section_b.found && data.section_b.verified_source ? data.section_b.url : null,
      lang: data.report_lang,
    });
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

    if (tab === "screenshot" && !(el("input-file").files || []).length) return showError(s.errNoFile);
    if ((tab === "url" || tab === "text") && !el(`input-${tab}`).value.trim()) return showError(s.errEmpty);

    btn.disabled = true;
    startProgress();
    const requestController = new AbortController();
    checkRequestController = requestController;
    try {
      if (tab === "screenshot") {
        const fd = new FormData();
        fd.append("file", el("input-file").files[0]);
        fd.append("lang", uiLang);
        resp = await fetch("/api/check/upload", { method: "POST", body: fd, signal: requestController.signal });
      } else {
        const content = el(`input-${tab}`).value.trim();
        resp = await fetch("/api/check", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ input_type: tab, content, lang: uiLang }),
          signal: requestController.signal,
        });
      }

      const payload = await resp.json();
      if (!resp.ok) {
        if (tab === "url" && resp.status === 422) {
          showError(s.errUrlFetch);
          return;
        }
        const detail = payload?.detail?.message || payload?.detail;
        showError(`${s.errRequest}${typeof detail === "string" ? `: ${detail}` : ""}`);
        return;
      }
      ok = true;
      stopProgress(true);
      renderPostReport(payload);
    } catch (err) {
      if (err.name !== "AbortError" && checkRequestController === requestController) {
        showError(`${s.errNetwork} (${err.message})`);
      }
    } finally {
      if (checkRequestController === requestController) {
        if (!ok) stopProgress(false);
        btn.disabled = false;
        checkRequestController = null;
      }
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
    setupScreenshotInput();
    el("btn-demo-toggle").addEventListener("click", () => {
      const menu = el("demo-menu");
      const open = menu.classList.toggle("hidden") === false;
      el("btn-demo-toggle").setAttribute("aria-expanded", open ? "true" : "false");
    });

    switchTab("text");
    applyLanguage(uiLang);

    const [cfg, demos] = await Promise.all([loadJSON("/api/config"), loadJSON("/api/demos")]);
    demoMode = !!(cfg && cfg.demo_mode);
    el("demo-banner").classList.toggle("hidden", !demoMode);
    // Demo 4 points at a site that no longer resolves, so it only shows an error: keep it out of the menu.
    demosData = ((demos && demos.demos) || []).filter((d) => d.id !== "demo_4");
    applyLanguage(uiLang);
  }

  boot();
})();
