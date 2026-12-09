import { t } from "../i18n.js";

export function renderSettingsView(container, state, onSave) {
  const lang = state.lang;
  const draft = state.settingsDraft || {};
  const p = state.profile || {};

  const cityVal = draft.city ?? p.city ?? "";
  const timeVal = draft.notify_time ?? p.notify_time ?? "07:00";
  const notifyChecked = draft.notify_enabled ?? Boolean(p.notify_enabled);
  const eveningChecked = draft.evening_feedback_enabled ?? Boolean(p.evening_feedback_enabled);

  container.innerHTML = `
    <section class="section">
      <div class="eyebrow"><span class="dot-accent"></span>${t(lang, "settingsEyebrow")}</div>
      <h1 class="section-title">${t(lang, "settingsTitle")}</h1>
      <p class="section-sub">${t(lang, "settingsSub")}</p>

      <form id="settings-form">
        <div class="field">
          <label for="city-input">${t(lang, "cityLabel")}</label>
          <input id="city-input" class="input" type="text" value="${cityVal}" placeholder="${t(lang, "cityPlaceholder")}" />
        </div>

        <div class="field">
          <label for="time-input">${t(lang, "timeLabel")}</label>
          <input id="time-input" class="input" type="text" value="${timeVal}" placeholder="07:00" />
        </div>

        <label class="check-row">
          <input id="notify-enabled" type="checkbox" ${notifyChecked ? "checked" : ""} />
          <span>${t(lang, "notifyMorning")}</span>
        </label>

        <label class="check-row">
          <input id="evening-enabled" type="checkbox" ${eveningChecked ? "checked" : ""} />
          <span>${t(lang, "notifyEvening")}</span>
        </label>

        <div class="btn-row">
          <button type="submit" class="btn">${t(lang, "save")}</button>
        </div>
      </form>

      ${state.settingsMessage ? `<p class="status-note ${state.settingsError ? "is-error" : ""}">${state.settingsMessage}</p>` : ""}
    </section>
  `;

  const form = container.querySelector("#settings-form");
  form?.addEventListener("submit", (e) => {
    e.preventDefault();
    const city = container.querySelector("#city-input").value.trim();
    const notifyTime = container.querySelector("#time-input").value.trim();
    const notifyEnabled = container.querySelector("#notify-enabled").checked;
    const eveningFeedbackEnabled = container.querySelector("#evening-enabled").checked;

    onSave({
      language: lang,
      city: city || null,
      notify_time: notifyTime || null,
      notify_enabled: notifyEnabled,
      evening_feedback_enabled: eveningFeedbackEnabled,
    });
  });
}