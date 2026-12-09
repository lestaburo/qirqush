import { localizeCondition, t } from "../i18n.js";

function formatTemp(val) {
  if (typeof val !== "number" || Number.isNaN(val)) return "—";
  const rounded = Math.round(val);
  return `${rounded > 0 ? `+${rounded}` : rounded}°`;
}

export function weatherIconSvg(conditionText = "", precipProb = 0) {
  const s = String(conditionText || "").toLowerCase();
  const isSnow = s.includes("snow") || s.includes("снег") || s.includes("ice");
  const isStorm = s.includes("storm") || s.includes("thunder") || s.includes("гроз");
  const isRain =
    isStorm ||
    s.includes("rain") ||
    s.includes("drizzle") ||
    s.includes("shower") ||
    s.includes("дожд") ||
    s.includes("лив") ||
    s.includes("морос") ||
    (typeof precipProb === "number" && precipProb >= 60);
  const isCloud =
    isRain ||
    isSnow ||
    s.includes("cloud") ||
    s.includes("overcast") ||
    s.includes("fog") ||
    s.includes("mist") ||
    s.includes("облач") ||
    s.includes("пасмур") ||
    s.includes("туман");

  if (isStorm) {
    return `<svg class="wx-icon" viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 16.5h11a4 4 0 0 0 .8-7.9A5.5 5.5 0 0 0 7.2 7.5 3.5 3.5 0 0 0 6 14.5"/><polyline points="13 13 10.5 18 13.5 18 11 22.5"/></svg>`;
  }
  if (isSnow) {
    return `<svg class="wx-icon" viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 16h11a4 4 0 0 0 .8-7.9A5.5 5.5 0 0 0 7.2 7 3.5 3.5 0 0 0 6 14"/><line x1="9" y1="19" x2="9" y2="19.01"/><line x1="12" y1="21" x2="12" y2="21.01"/><line x1="15" y1="19" x2="15" y2="19.01"/></svg>`;
  }
  if (isRain) {
    return `<svg class="wx-icon" viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 16h11a4 4 0 0 0 .8-7.9A5.5 5.5 0 0 0 7.2 7 3.5 3.5 0 0 0 6 14"/><line x1="8.5" y1="18.5" x2="7.5" y2="21.5"/><line x1="12.5" y1="18.5" x2="11.5" y2="21.5"/><line x1="16.5" y1="18.5" x2="15.5" y2="21.5"/></svg>`;
  }
  if (isCloud) {
    return `<svg class="wx-icon" viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M17.5 19H7a4.5 4.5 0 0 1-.4-9A6 6 0 0 1 18.2 8.5 4 4 0 0 1 17.5 19Z"/></svg>`;
  }
  return `<svg class="wx-icon" viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="4.5"/><line x1="12" y1="2.5" x2="12" y2="5"/><line x1="12" y1="19" x2="12" y2="21.5"/><line x1="4.9" y1="4.9" x2="6.7" y2="6.7"/><line x1="17.3" y1="17.3" x2="19.1" y2="19.1"/><line x1="2.5" y1="12" x2="5" y2="12"/><line x1="19" y1="12" x2="21.5" y2="12"/><line x1="4.9" y1="19.1" x2="6.7" y2="17.3"/><line x1="17.3" y1="6.7" x2="19.1" y2="4.9"/></svg>`;
}

function renderTempCurve(now) {
  const base = typeof now?.temperature === "number" ? now.temperature : 12;
  const feels = typeof now?.feels_like === "number" ? now.feels_like : base;
  const p1 = Math.round(base - 2);
  const p2 = Math.round(feels);
  const p3 = Math.round(base + 1);
  const p4 = Math.round(base - 1);
  const vals = [p1, p2, p3, p4];
  const minV = Math.min(...vals) - 2;
  const maxV = Math.max(...vals) + 2;
  const span = Math.max(maxV - minV, 1);
  const xs = [24, 118, 212, 306];
  const ys = vals.map((v) => Math.round(56 - ((v - minV) / span) * 38));

  const pathD = `M ${xs[0]} ${ys[0]} C 70 ${ys[0]}, 72 ${ys[1]}, ${xs[1]} ${ys[1]} C 164 ${ys[1]}, 166 ${ys[2]}, ${xs[2]} ${ys[2]} C 258 ${ys[2]}, 260 ${ys[3]}, ${xs[3]} ${ys[3]}`;

  return `
    <div class="curve-card">
      <svg class="curve-svg" viewBox="0 0 330 76" aria-hidden="true">
        <line x1="16" y1="62" x2="314" y2="62" stroke="currentColor" stroke-opacity="0.16" stroke-width="1" stroke-dasharray="3 3" />
        <path d="${pathD}" fill="none" stroke="currentColor" class="wx-icon" stroke-width="2.2" stroke-linecap="round" />
        ${xs
          .map(
            (x, i) => `
          <circle cx="${x}" cy="${ys[i]}" r="${i === 1 ? 4.5 : 3}" fill="currentColor" class="${i === 1 ? "wx-icon" : ""}" />
          <text x="${x}" y="${ys[i] - 8}" text-anchor="middle" font-size="10" fill="currentColor" font-family="JetBrains Mono, monospace">${formatTemp(vals[i])}</text>
        `
          )
          .join("")}
      </svg>
    </div>
  `;
}

export function renderTodayView(
  container,
  state,
  onFeedback,
  onRefresh,
  onOpenSettings,
  onAskQuestion
) {
  const lang = state.lang;

  if (!state.profile?.city) {
    container.innerHTML = `
      <section class="hero">
        <div class="eyebrow"><span class="dot-accent"></span>${t(lang, "setupEyebrow")}</div>
        <h1 class="hero-city">${t(lang, "cityNotSelected")}</h1>
        <p class="section-sub" style="margin-top:10px;">
          ${t(lang, "cityNotSelectedSub")}
        </p>
        ${state.error ? `<p class="status-note is-error">${state.error}</p>` : ""}
        <div class="btn-row">
          <button class="btn" id="go-settings-btn">${t(lang, "openSettings")} →</button>
        </div>
      </section>
    `;
    container.querySelector("#go-settings-btn")?.addEventListener("click", onOpenSettings);
    return;
  }

  if (state.error) {
    container.innerHTML = `
      <section class="hero">
        <div class="eyebrow"><span class="dot-accent" style="background:var(--crimson);"></span>${t(lang, "navToday")}</div>
        <h1 class="hero-city">${state.profile.city}</h1>
        <p class="status-note is-error">${state.error}</p>
        <div class="btn-row">
          <button class="btn-ghost" id="retry-now-btn">${t(lang, "retry")}</button>
        </div>
      </section>
    `;
    container.querySelector("#retry-now-btn")?.addEventListener("click", onRefresh);
    return;
  }

  const now = state.now;
  if (!now) {
    container.innerHTML = `<section class="section"><p class="section-sub">${t(lang, "loadingNow")}</p></section>`;
    return;
  }

  const localizedCond = localizeCondition(now.condition, lang);
  const layersHtml = (now.outfit?.layers || [])
    .map(
      (layer, idx) => `
      <div class="row-item">
        <span class="row-label">${layer}</span>
        <span class="row-detail">0${idx + 1}</span>
      </div>
    `
    )
    .join("");

  const comfortVal = state.profile.comfort_offset ?? 0;

  container.innerHTML = `
    <section class="hero">
      <div class="eyebrow">
        <span class="dot-accent"></span>
        ${weatherIconSvg(now.condition, now.precipitation_prob)}
        <span>${localizedCond || t(lang, "navToday")}</span>
      </div>
      <div class="hero-row">
        <h1 class="hero-city">${now.city}</h1>
        <div class="hero-temp">${formatTemp(now.temperature)}</div>
      </div>

      <div class="metrics-grid">
        <div class="metric-cell">
          <div class="metric-label">${t(lang, "feelsLike")}</div>
          <div class="metric-value">${formatTemp(now.feels_like)}</div>
        </div>
        <div class="metric-cell">
          <div class="metric-label">${t(lang, "wind")}</div>
          <div class="metric-value">${now.wind_speed != null ? `${Math.round(now.wind_speed)} ${t(lang, "windUnit")}` : "—"}</div>
        </div>
        <div class="metric-cell">
          <div class="metric-label">${t(lang, "precip")}</div>
          <div class="metric-value">${now.precipitation_prob != null ? `${now.precipitation_prob}%` : "—"}</div>
        </div>
      </div>

      ${renderTempCurve(now)}

      <div class="tags">
        <span class="tag is-blue">${t(lang, "brand")}</span>
      </div>
    </section>

    <section class="section">
      <h2 class="section-title">${t(lang, "layersTitle")}</h2>
      <p class="section-sub">${now.outfit?.summary || t(lang, "layersSub")}</p>
      <div>${layersHtml}</div>
    </section>

    <section class="section">
      <h2 class="section-title">${t(lang, "askTitle")}</h2>
      <p class="section-sub">${t(lang, "askSub")}</p>
      <form id="wardrobe-ask-form" class="ask-form">
        <input
          id="wardrobe-ask-input"
          class="input"
          type="text"
          placeholder="${t(lang, "askPlaceholder")}"
          value="${state.askDraft || ""}"
          ${state.askLoading ? "disabled" : ""}
        />
        <button type="submit" class="btn" ${state.askLoading ? "disabled" : ""}>
          ${state.askLoading ? t(lang, "askThinking") : t(lang, "askBtn")}
        </button>
      </form>
      ${state.askAnswer ? `<p class="status-note">${state.askAnswer}</p>` : ""}
      ${state.askError ? `<p class="status-note is-error">${state.askError}</p>` : ""}
    </section>

    <section class="section">
      <h2 class="section-title">${t(lang, "feedbackTitle")}</h2>
      <p class="section-sub">${t(lang, "feedbackSub")}</p>
      <div class="btn-row">
        <button class="btn-ghost ${state.feedbackSent === "cold" ? "is-selected" : ""}" data-fb="cold">${t(lang, "cold")}</button>
        <button class="btn-ghost ${state.feedbackSent === "ok" ? "is-selected" : ""}" data-fb="ok">${t(lang, "ok")}</button>
        <button class="btn-ghost ${state.feedbackSent === "hot" ? "is-selected" : ""}" data-fb="hot">${t(lang, "hot")}</button>
        <button class="btn-ghost" id="refresh-now-btn">${t(lang, "refresh")}</button>
      </div>
      ${state.feedbackStatus ? `<p class="status-note">${state.feedbackStatus}</p>` : ""}
    </section>
  `;

  container.querySelectorAll("[data-fb]").forEach((btn) => {
    btn.addEventListener("click", () => onFeedback(btn.dataset.fb));
  });
  container.querySelector("#refresh-now-btn")?.addEventListener("click", onRefresh);

  const askForm = container.querySelector("#wardrobe-ask-form");
  const askInput = container.querySelector("#wardrobe-ask-input");
  askInput?.addEventListener("input", (e) => {
    state.askDraft = e.target.value;
  });
  askForm?.addEventListener("submit", (e) => {
    e.preventDefault();
    const q = (askInput?.value || "").trim();
    if (!q || state.askLoading) return;
    onAskQuestion?.(q);
  });
}