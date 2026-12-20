(() => {
  const strings = {
    en: {
      title: "Report or submit evidence",
      subtitle: "Send a correction or supporting evidence for review.",
      back: "Back to StudySafe",
      review: "All submissions are pending review. Agency evidence does not automatically add a verified source.",
      role: "I am submitting as",
      public: "Public user",
      agency: "Scholarship agency / provider",
      scholarship: "Scholarship or report title",
      source: "Related official source link (optional)",
      organization: "Agency / organization name (optional)",
      organizationRequired: "Agency / organization name",
      contact: "Contact email (optional)",
      message: "What should we review?",
      images: "Attach evidence images (up to 4, 5 MB each)",
      submit: "Submit for review",
      privacyNote: "What we keep: the details and images you send, and your email if you give one. We use them only to review this report and contact you about it. Do not include ID card, passport or bank account numbers; cover them in images.",
      privacyConsent: "I agree to StudySafe keeping this information to review my report.",
      sending: "Submitting…",
      success: "Submitted and pending review.",
      invalidFiles: "Attach at most 4 PNG, JPG, or WEBP images, each no larger than 5 MB.",
      failure: "Could not submit",
    },
    th: {
      title: "รายงานหรือส่งหลักฐาน",
      subtitle: "ส่งข้อมูลแก้ไขหรือหลักฐานประกอบเพื่อตรวจสอบ",
      back: "กลับไป StudySafe",
      review: "ข้อมูลทั้งหมดจะรอตรวจสอบ หลักฐานจากหน่วยงานจะไม่เพิ่มแหล่งที่ยืนยันโดยอัตโนมัติ",
      role: "ส่งข้อมูลในฐานะ",
      public: "ผู้ใช้ทั่วไป",
      agency: "หน่วยงาน / ผู้ให้ทุน",
      scholarship: "ชื่อทุนหรือหัวข้อรายงาน",
      source: "ลิงก์แหล่งข้อมูลทางการที่เกี่ยวข้อง (ไม่บังคับ)",
      organization: "ชื่อหน่วยงาน (ไม่บังคับ)",
      organizationRequired: "ชื่อหน่วยงาน",
      contact: "อีเมลติดต่อ (ไม่บังคับ)",
      message: "ต้องการให้ตรวจสอบเรื่องใด",
      images: "แนบภาพหลักฐาน (สูงสุด 4 ภาพ ภาพละ 5 MB)",
      submit: "ส่งเพื่อตรวจสอบ",
      privacyNote: "ข้อมูลที่เราเก็บ: รายละเอียดและรูปที่คุณส่ง และอีเมลถ้าคุณใส่ไว้ เราใช้เพื่อตรวจสอบรายงานนี้และติดต่อกลับเรื่องรายงานนี้เท่านั้น อย่าใส่เลขบัตรประชาชน พาสปอร์ต หรือเลขบัญชีธนาคาร และปิดข้อมูลเหล่านี้ในรูปก่อนส่ง",
      privacyConsent: "ฉันยินยอมให้ StudySafe เก็บข้อมูลนี้เพื่อตรวจสอบรายงานของฉัน",
      sending: "กำลังส่ง…",
      success: "ส่งแล้วและอยู่ระหว่างรอตรวจสอบ",
      invalidFiles: "แนบภาพ PNG, JPG หรือ WEBP ได้สูงสุด 4 ภาพ ภาพละไม่เกิน 5 MB",
      failure: "ส่งไม่สำเร็จ",
    },
  };

  const el = (id) => document.getElementById(id);
  const params = new URLSearchParams(window.location.search);
  const lang = params.get("lang") === "th" ? "th" : "en";
  const t = strings[lang];

  document.documentElement.lang = lang;
  el("page-title").textContent = t.title;
  el("page-subtitle").textContent = t.subtitle;
  el("back-link").textContent = t.back;
  el("review-note").textContent = t.review;
  el("role-label").textContent = t.role;
  el("public-option").textContent = t.public;
  el("agency-option").textContent = t.agency;
  el("scholarship-label").textContent = t.scholarship;
  el("source-label").textContent = t.source;
  el("contact-label").textContent = t.contact;
  el("message-label").textContent = t.message;
  el("images-label").textContent = t.images;
  el("submit-button").textContent = t.submit;
  el("privacy-note").textContent = t.privacyNote;
  el("privacy-consent-label").textContent = t.privacyConsent;
  el("scholarship-name").value = params.get("scholarship") || "";
  el("source-url").value = params.get("source_url") || "";

  function updateOrganizationRequirement() {
    const required = el("submission-role").value === "agency";
    el("organization-name").required = required;
    el("organization-label").textContent = required ? t.organizationRequired : t.organization;
  }
  el("submission-role").addEventListener("change", updateOrganizationRequirement);
  updateOrganizationRequirement();

  el("evidence-images").addEventListener("change", () => {
    const files = Array.from(el("evidence-images").files || []);
    el("file-list").textContent = files.map((file) => `${file.name} (${(file.size / 1024).toFixed(0)} KB)`).join(" · ");
  });

  el("report-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    const status = el("submit-status");
    const button = el("submit-button");
    const files = Array.from(el("evidence-images").files || []);
    if (files.length > 4 || files.some((file) => file.size > 5 * 1024 * 1024 || !["image/png", "image/jpeg", "image/webp"].includes(file.type))) {
      status.textContent = t.invalidFiles;
      return;
    }

    const body = new FormData();
    body.append("submission_type", el("submission-role").value);
    body.append("scholarship_name", el("scholarship-name").value.trim());
    body.append("source_url", el("source-url").value.trim());
    body.append("organization_name", el("organization-name").value.trim());
    body.append("contact_email", el("contact-email").value.trim());
    body.append("message", el("message").value.trim());
    files.forEach((file) => body.append("evidence", file, file.name));

    button.disabled = true;
    button.textContent = t.sending;
    status.textContent = "";
    try {
      const response = await fetch("/api/submissions", { method: "POST", body });
      const result = await response.json();
      if (!response.ok) throw new Error(typeof result.detail === "string" ? result.detail : "Submission failed.");
      status.textContent = `${t.success} (${result.id})`;
    } catch (error) {
      status.textContent = `${t.failure}: ${error.message}`;
    } finally {
      button.disabled = false;
      button.textContent = t.submit;
    }
  });
})();
