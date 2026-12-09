const LANG_KEY = "qirqush_lang";
const THEME_KEY = "qirqush_theme";

export const TRANSLATIONS = {
  en: {
    brand: "qırquş",
    footerBrand: "lestaburo",
    navToday: "Today",
    navWeek: "7 Days",
    navSettings: "Settings",
    navGuide: "Guide",
    setupEyebrow: "desk instrument",
    cityNotSelected: "No city selected",
    cityNotSelectedSub: "Set a city in settings to start your desk weather & layer readout.",
    openSettings: "Open settings",
    retry: "Retry",
    refresh: "Refresh",
    loadingNow: "Reading live metrics...",
    loadingWeek: "Loading 7-day forecast...",
    feelsLike: "Feels like",
    wind: "Wind",
    windUnit: "m/s",
    precip: "Precip",
    layersTitle: "Layers & kit",
    layersSub: "Calibrated to current temperature, wind, and your comfort offset.",
    askTitle: "Ask about wardrobe & weather",
    askSub: "Ask what to wear for your plans, commute, or evening chill.",
    askPlaceholder: "e.g. Will a light jacket be enough tonight?",
    askBtn: "Ask",
    askThinking: "Thinking...",
    askErr: "Could not get an answer right now.",
    feedbackTitle: "How did it feel?",
    feedbackSub: "Tunes future layer recommendations to your thermal baseline.",
    cold: "Cold",
    ok: "Just right",
    hot: "Warm",
    noLog: "No forecast log available to rate.",
    feedbackSaved: "Feedback saved.",
    feedbackErr: "Failed to save feedback",
    weekEyebrow: "weekly curve",
    weekTitle: "7 Days",
    weekSub: "Daily high, low, and precipitation probability.",
    precipShort: "precip",
    settingsEyebrow: "preferences",
    settingsTitle: "Settings",
    settingsSub: "Default city, morning briefing time, and evening check-in.",
    cityLabel: "City",
    cityPlaceholder: "Baku",
    timeLabel: "Morning briefing time (HH:MM)",
    notifyMorning: "Morning weather & outfit briefing",
    notifyEvening: "Evening thermal feedback prompt",
    save: "Save",
    saved: "Saved.",
    saveErr: "Failed to save",
    guideEyebrow: "guide & feedback",
    guideTitle: "Guide & Bug Report",
    guideSub: "How layers adapt to your comfort offset and how to report an issue.",
    guideHowTitle: "How comfort tuning works",
    guideHowBody: "Rate how an outfit felt on Today or in evening check-ins. Your comfort offset shifts layer selection smoothly.",
    bugLabel: "Describe the issue",
    bugPlaceholder: "What happened and on which screen?",
    bugSend: "Send bug report",
    bugTooShort: "Write at least a few words so the report is clear.",
    bugSent: "Bug report sent. Thank you.",
    bugErr: "Failed to send bug report.",
    authErr: "Open qırqush from the Telegram bot button — Telegram initData is required for sign-in.",
    loadNowErr: "Failed to load forecast",
    loadWeekErr: "Failed to load weekly forecast",
    comfortPrefix: "comfort",
  },
  ru: {
    brand: "qırquş",
    footerBrand: "lestaburo",
    navToday: "Сегодня",
    navWeek: "7 дней",
    navSettings: "Настройки",
    navGuide: "Помощь",
    setupEyebrow: "прибор готов",
    cityNotSelected: "Город не выбран",
    cityNotSelectedSub: "Укажи город в настройках, чтобы запустить сводку и подбор слоёв на столе.",
    openSettings: "Открыть настройки",
    retry: "Повторить",
    refresh: "Обновить",
    loadingNow: "Считываю показания...",
    loadingWeek: "Загружаю недельный прогноз...",
    feelsLike: "Ощущается",
    wind: "Ветер",
    windUnit: "м/с",
    precip: "Осадки",
    layersTitle: "Слои и комплект",
    layersSub: "Рекомендация под текущую температуру, ветер и твой профиль.",
    askTitle: "Вопрос по гардеробу и погоде",
    askSub: "Спроси, как одеться под планы, дорогу или вечернюю прохладу.",
    askPlaceholder: "Например: хватит ли лёгкой куртки вечером?",
    askBtn: "Спросить",
    askThinking: "Думаю...",
    askErr: "Не удалось получить ответ.",
    feedbackTitle: "Оценка ощущений",
    feedbackSub: "Помогает точнее подбирать слои для следующих выходов.",
    cold: "Холодно",
    ok: "Норм",
    hot: "Жарко",
    noLog: "Нет записи выхода для оценки.",
    feedbackSaved: "Оценка сохранена.",
    feedbackErr: "Ошибка отправки оценки",
    weekEyebrow: "недельный ход",
    weekTitle: "7 дней",
    weekSub: "Максимум, минимум и вероятность осадков по дням.",
    precipShort: "осадки",
    settingsEyebrow: "конфигурация",
    settingsTitle: "Настройки",
    settingsSub: "Город, утренняя сводка и вечерний отклик.",
    cityLabel: "Город",
    cityPlaceholder: "Баку",
    timeLabel: "Время утренней сводки (HH:MM)",
    notifyMorning: "Утренний прогноз и подбор одежды",
    notifyEvening: "Вечерний вопрос об ощущениях",
    save: "Сохранить",
    saved: "Сохранено.",
    saveErr: "Ошибка сохранения",
    guideEyebrow: "помощь и отклик",
    guideTitle: "Помощь и баг-репорт",
    guideSub: "Как подбираются слои и куда отправить описание ошибки.",
    guideHowTitle: "Как работает подстройка комфорта",
    guideHowBody: "Отмечай, как ощущался комплект на главном экране или в вечернем замере — сдвиг комфорта плавно уточняет слои.",
    bugLabel: "Описание проблемы",
    bugPlaceholder: "Что пошло не так и на каком экране?",
    bugSend: "Отправить баг-репорт",
    bugTooShort: "Напиши пару слов, чтобы было понятно, в чём дело.",
    bugSent: "Баг-репорт отправлен. Спасибо.",
    bugErr: "Не удалось отправить баг-репорт.",
    authErr: "Открой qırqush через кнопку бота в Telegram — для входа нужен Telegram initData.",
    loadNowErr: "Не удалось загрузить прогноз",
    loadWeekErr: "Не удалось загрузить прогноз на неделю",
    comfortPrefix: "комфорт",
  },
};

const CONDITION_MAP = [
  { keys: ["пасмур", "overcast"], en: "Overcast", ru: "Пасмурно" },
  { keys: ["облач", "cloudy", "partly"], en: "Partly cloudy", ru: "Переменная облачность" },
  { keys: ["ясно", "clear", "sunny", "солн"], en: "Clear sky", ru: "Ясно" },
  { keys: ["туман", "fog", "mist"], en: "Fog", ru: "Туман" },
  { keys: ["морос", "drizzle"], en: "Drizzle", ru: "Морось" },
  { keys: ["лив", "shower"], en: "Rain showers", ru: "Ливень" },
  { keys: ["дожд", "rain"], en: "Rain", ru: "Дождь" },
  { keys: ["гроз", "thunder", "storm"], en: "Thunderstorm", ru: "Гроза" },
  { keys: ["снег", "snow"], en: "Snow", ru: "Снег" },
];

export function localizeCondition(raw, lang) {
  if (!raw) return "";
  const normLang = lang === "ru" ? "ru" : "en";
  const lower = String(raw).toLowerCase();
  for (const entry of CONDITION_MAP) {
    if (entry.keys.some((k) => lower.includes(k))) {
      return entry[normLang];
    }
  }
  return raw;
}

export function getInitialLang() {
  const saved = localStorage.getItem(LANG_KEY);
  if (saved === "ru" || saved === "en") return saved;
  return "en";
}

export function setStoredLang(lang) {
  localStorage.setItem(LANG_KEY, lang === "ru" ? "ru" : "en");
}

export function getInitialTheme() {
  const saved = localStorage.getItem(THEME_KEY);
  if (saved === "dark" || saved === "light") return saved;
  const tgScheme = window.Telegram?.WebApp?.colorScheme;
  if (tgScheme === "dark" || tgScheme === "light") return tgScheme;
  return window.matchMedia?.("(prefers-color-scheme: dark)").matches ? "dark" : "light";
}

export function setStoredTheme(theme) {
  const next = theme === "dark" ? "dark" : "light";
  localStorage.setItem(THEME_KEY, next);
  document.documentElement.dataset.theme = next;
  const tg = window.Telegram?.WebApp;
  if (tg) {
    const hex = next === "dark" ? "#090c12" : "#eef2f8";
    tg.setHeaderColor?.(hex);
    tg.setBackgroundColor?.(hex);
  }
}

export function t(lang, key) {
  const dict = TRANSLATIONS[lang] || TRANSLATIONS.en;
  return dict[key] ?? TRANSLATIONS.en[key] ?? key;
}