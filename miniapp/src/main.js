import { api, getInitData } from "./api.js";
import {
  getInitialLang,
  getInitialTheme,
  setStoredLang,
  setStoredTheme,
  t,
} from "./i18n.js";
import { renderGuideView } from "./components/GuideView.js";
import { renderSettingsView } from "./components/SettingsView.js";
import { renderTodayView } from "./components/TodayView.js";
import { renderWeekView } from "./components/WeekView.js";

const tg = window.Telegram?.WebApp;
if (tg) {
  tg.ready();
  tg.expand();
}

const THEME_LOGOS = {
  light: "./assets/light_theme_header_logo.svg",
  dark: "./assets/dark_theme_header_logo.svg",
};

const SUN_ICON = `<svg viewBox="0 0 20 20" width="13" height="13" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><circle cx="10" cy="10" r="3.5"/><path d="M10 2v2M10 16v2M2 10h2M16 10h2M4.3 4.3l1.4 1.4M14.3 14.3l1.4 1.4M15.7 4.3l-1.4 1.4M5.7 14.3l-1.4 1.4"/></svg>`;
const MOON_ICON = `<svg viewBox="0 0 20 20" width="13" height="13" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M16.5 12.6A7 7 0 0 1 7.4 3.5a7 7 0 1 0 9.1 9.1Z"/></svg>`;

const initialTheme = getInitialTheme();
setStoredTheme(initialTheme);

const state = {
  lang: getInitialLang(),
  theme: initialTheme,
  tab: "today",
  profile: null,
  settingsDraft: null,
  now: null,
  week: null,
  error: null,
  feedbackSent: null,
  feedbackStatus: "",
  settingsMessage: "",
  settingsError: false,
  askDraft: "",
  askAnswer: "",
  askError: "",
  askLoading: false,
  bugDraft: "",
  bugMessage: "",
  bugError: false,
  bugSending: false,
};

const appRoot = document.getElementById("app");

function renderShell() {
  const lang = state.lang;
  const logoSrc = THEME_LOGOS[state.theme] || THEME_LOGOS.light;
  document.documentElement.lang = lang;

  appRoot.innerHTML = `
    <div class="page">
      <header class="topbar glass-panel">
        <div class="brand-wrap">
          <img class="brand-logo-img" src="${logoSrc}" alt="qırquş" />
          <div class="brand">${t(lang, "brand")}</div>
        </div>
        <div class="topbar-right">
          <nav class="nav">
            <button class="nav-btn ${state.tab === "today" ? "is-active" : ""}" data-tab="today">${t(lang, "navToday")}</button>
            <button class="nav-btn ${state.tab === "week" ? "is-active" : ""}" data-tab="week">${t(lang, "navWeek")}</button>
            <button class="nav-btn ${state.tab === "settings" ? "is-active" : ""}" data-tab="settings">${t(lang, "navSettings")}</button>
            <button class="nav-btn ${state.tab === "guide" ? "is-active" : ""}" data-tab="guide">${t(lang, "navGuide")}</button>
          </nav>
          <div class="pill-group" role="group" aria-label="Theme">
            <button class="pill-btn ${state.theme === "light" ? "is-active" : ""}" data-theme="light" aria-label="Light theme">${SUN_ICON}</button>
            <button class="pill-btn ${state.theme === "dark" ? "is-active" : ""}" data-theme="dark" aria-label="Dark theme">${MOON_ICON}</button>
          </div>
          <div class="pill-group" role="group" aria-label="Language">
            <button class="pill-btn ${lang === "en" ? "is-active" : ""}" data-lang="en">EN</button>
            <button class="pill-btn ${lang === "ru" ? "is-active" : ""}" data-lang="ru">RU</button>
          </div>
        </div>
      </header>
      <main id="view-root"></main>
      <footer class="footer">
        <span>${t(lang, "brand")}</span>
        <span class="footer-mark">${t(lang, "footerBrand")}</span>
      </footer>
    </div>
  `;

  appRoot.querySelectorAll("[data-theme]").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.theme = btn.dataset.theme;
      setStoredTheme(state.theme);
      renderShell();
    });
  });

  appRoot.querySelectorAll("[data-tab]").forEach((btn) => {
    btn.addEventListener("click", () => switchTab(btn.dataset.tab));
  });

  appRoot.querySelectorAll("[data-lang]").forEach((btn) => {
    btn.addEventListener("click", () => handleLanguageSwitch(btn.dataset.lang));
  });

  const viewRoot = document.getElementById("view-root");
  if (state.tab === "today") {
    renderTodayView(
      viewRoot,
      state,
      handleFeedback,
      loadNow,
      () => switchTab("settings"),
      handleAskQuestion
    );
  } else if (state.tab === "week") {
    renderWeekView(viewRoot, state, loadWeek);
  } else if (state.tab === "guide") {
    renderGuideView(viewRoot, state, handleSubmitBug);
  } else {
    renderSettingsView(viewRoot, state, handleSaveSettings);
  }
}

async function handleLanguageSwitch(nextLang) {
  if (nextLang !== "en" && nextLang !== "ru") return;
  state.lang = nextLang;
  setStoredLang(nextLang);
  state.now = null;
  state.week = null;
  state.askAnswer = "";
  state.askError = "";
  renderShell();

  if (getInitData()) {
    try {
      state.profile = await api.updateSettings({ language: nextLang });
    } catch (_) {
      // локальный выбор языка уже применён
    }
    if (state.profile?.city) {
      if (state.tab === "today") await loadNow();
      else if (state.tab === "week") await loadWeek();
    }
  }
}

async function loadNow() {
  state.error = null;
  state.now = null;
  renderShell();
  try {
    state.now = await api.getNow();
  } catch (err) {
    state.error = err.message || t(state.lang, "loadNowErr");
  }
  renderShell();
}

async function loadWeek() {
  state.error = null;
  state.week = null;
  renderShell();
  try {
    state.week = await api.getWeek();
  } catch (err) {
    state.error = err.message || t(state.lang, "loadWeekErr");
  }
  renderShell();
}

async function switchTab(tab) {
  state.tab = tab;
  state.error = null;
  state.settingsMessage = "";
  renderShell();

  if (tab === "today" && !state.now && state.profile?.city) {
    await loadNow();
  } else if (tab === "week" && !state.week && state.profile?.city) {
    await loadWeek();
  }
}

async function handleFeedback(feedback) {
  if (!state.now?.log_id) {
    state.feedbackStatus = t(state.lang, "noLog");
    renderShell();
    return;
  }
  try {
    await api.sendFeedback(state.now.log_id, feedback);
    state.feedbackSent = feedback;
    state.feedbackStatus = t(state.lang, "feedbackSaved");
  } catch (err) {
    state.feedbackStatus = err.message || t(state.lang, "feedbackErr");
  }
  renderShell();
}

async function handleAskQuestion(question) {
  state.askLoading = true;
  state.askError = "";
  state.askAnswer = "";
  renderShell();
  try {
    const res = await api.askAssistant(question);
    state.askAnswer = res?.answer || "";
    state.askDraft = "";
  } catch (err) {
    state.askError = err.message || t(state.lang, "askErr");
  } finally {
    state.askLoading = false;
  }
  renderShell();
}

async function handleSubmitBug(message) {
  state.bugSending = true;
  state.bugMessage = "";
  state.bugError = false;
  renderShell();
  try {
    await api.sendBugReport(message);
    state.bugDraft = "";
    state.bugMessage = t(state.lang, "bugSent");
    state.bugError = false;
  } catch (err) {
    state.bugMessage = err.message || t(state.lang, "bugErr");
    state.bugError = true;
  } finally {
    state.bugSending = false;
  }
  renderShell();
}

async function handleSaveSettings(payload) {
  state.settingsDraft = payload;
  state.settingsMessage = "";
  state.settingsError = false;
  try {
    state.profile = await api.updateSettings({ ...payload, language: state.lang });
    state.settingsDraft = null;
    state.now = null;
    state.week = null;
    state.settingsMessage = t(state.lang, "saved");
    state.settingsError = false;
  } catch (err) {
    const rawMsg = err.message || "";
    state.settingsMessage =
      rawMsg === "Missing Telegram initData" ? t(state.lang, "authErr") : rawMsg || t(state.lang, "saveErr");
    state.settingsError = true;
  }
  renderShell();
}

async function init() {
  renderShell();
  if (!getInitData()) {
    state.error = t(state.lang, "authErr");
  }
  try {
    state.profile = await api.getUser();
    if (state.profile?.language === "ru" || state.profile?.language === "en") {
      state.lang = state.profile.language;
      setStoredLang(state.lang);
    }
    state.error = null;
    if (state.profile.city) {
      await loadNow();
    } else {
      renderShell();
    }
  } catch (err) {
    const rawMsg = err.message || "";
    state.error =
      rawMsg === "Missing Telegram initData" ? t(state.lang, "authErr") : rawMsg || t(state.lang, "authErr");
    renderShell();
  }
}

init();