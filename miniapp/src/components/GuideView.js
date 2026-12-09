import { t } from "../i18n.js";

export function renderGuideView(container, state, onSubmitBug) {
  const lang = state.lang;

  container.innerHTML = `
    <section class="section">
      <div class="eyebrow"><span class="dot-accent"></span>${t(lang, "guideEyebrow")}</div>
      <h1 class="section-title">${t(lang, "guideTitle")}</h1>
      <p class="section-sub">${t(lang, "guideSub")}</p>

      <div class="row-item">
        <div>
          <div class="row-label">${t(lang, "guideHowTitle")}</div>
          <div class="status-note" style="margin-top:4px;">${t(lang, "guideHowBody")}</div>
        </div>
      </div>

      <form id="bug-report-form" style="margin-top:16px;">
        <div class="field">
          <label for="bug-input">${t(lang, "bugLabel")}</label>
          <textarea id="bug-input" class="input textarea" rows="3" placeholder="${t(lang, "bugPlaceholder")}" ${state.bugSending ? "disabled" : ""}>${state.bugDraft || ""}</textarea>
        </div>
        <div class="btn-row">
          <button type="submit" class="btn" ${state.bugSending ? "disabled" : ""}>${t(lang, "bugSend")}</button>
        </div>
      </form>

      ${state.bugMessage ? `<p class="status-note ${state.bugError ? "is-error" : ""}">${state.bugMessage}</p>` : ""}
    </section>
  `;

  const textarea = container.querySelector("#bug-input");
  textarea?.addEventListener("input", (e) => {
    state.bugDraft = e.target.value;
  });

  const form = container.querySelector("#bug-report-form");
  form?.addEventListener("submit", (e) => {
    e.preventDefault();
    const msg = (textarea?.value || "").trim();
    if (msg.length < 3) {
      state.bugMessage = t(lang, "bugTooShort");
      state.bugError = true;
      renderGuideView(container, state, onSubmitBug);
      return;
    }
    onSubmitBug(msg);
  });
}