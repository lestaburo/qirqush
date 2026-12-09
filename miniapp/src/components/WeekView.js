import { localizeCondition, t } from "../i18n.js";
import { weatherIconSvg } from "./TodayView.js";

const WEEKDAYS_EN = [
  "Sunday",
  "Monday",
  "Tuesday",
  "Wednesday",
  "Thursday",
  "Friday",
  "Saturday",
];
const WEEKDAYS_RU = [
  "воскресенье",
  "понедельник",
  "вторник",
  "среда",
  "четверг",
  "пятница",
  "суббота",
];

const MONTHS_EN = [
  "January",
  "February",
  "March",
  "April",
  "May",
  "June",
  "July",
  "August",
  "September",
  "October",
  "November",
  "December",
];
const MONTHS_RU = [
  "января",
  "февраля",
  "марта",
  "апреля",
  "мая",
  "июня",
  "июля",
  "августа",
  "сентября",
  "октября",
  "ноября",
  "декабря",
];

function fmt(val) {
  if (typeof val !== "number" || Number.isNaN(val)) return "—";
  const r = Math.round(val);
  return `${r > 0 ? `+${r}` : r}°`;
}

function parseDateParts(rawDate) {
  if (!rawDate) return null;
  const str = String(rawDate).trim();

  const isoMatch = /^(\d{4})-(\d{2})-(\d{2})/.exec(str);
  if (isoMatch) {
    const year = Number(isoMatch[1]);
    const monthIdx = Number(isoMatch[2]) - 1;
    const day = Number(isoMatch[3]);
    const utcDate = new Date(Date.UTC(year, monthIdx, day));
    if (Number.isNaN(utcDate.getTime())) return null;
    return {
      weekdayIdx: utcDate.getUTCDay(),
      monthIdx,
      day,
    };
  }

  const parsed = new Date(str);
  if (Number.isNaN(parsed.getTime())) return null;
  return {
    weekdayIdx: parsed.getDay(),
    monthIdx: parsed.getMonth(),
    day: parsed.getDate(),
  };
}

function formatDayLabel(rawDate, lang) {
  const parts = parseDateParts(rawDate);
  if (!parts) {
    return rawDate ? String(rawDate) : "";
  }

  const isRu = lang === "ru";
  const wd = (isRu ? WEEKDAYS_RU : WEEKDAYS_EN)[parts.weekdayIdx] ?? "";
  const mon = (isRu ? MONTHS_RU : MONTHS_EN)[parts.monthIdx] ?? "";

  if (isRu) {
    return `${wd}, ${parts.day} ${mon}`;
  }
  return `${wd}, ${mon} ${parts.day}`;
}

export function renderWeekView(container, state, onRefresh) {
  const lang = state.lang;

  if (state.error) {
    container.innerHTML = `
      <section class="section">
        <h1 class="section-title">${t(lang, "navWeek")}</h1>
        <p class="status-note is-error">${state.error}</p>
        <div class="btn-row"><button class="btn-ghost" id="retry-week-btn">${t(lang, "retry")}</button></div>
      </section>
    `;
    container.querySelector("#retry-week-btn")?.addEventListener("click", onRefresh);
    return;
  }

  const week = state.week;
  if (!week) {
    container.innerHTML = `<section class="section"><p class="section-sub">${t(lang, "loadingWeek")}</p></section>`;
    return;
  }

  const rows = (week.days || [])
    .map(
      (day) => `
      <div class="row-item">
        <div class="row-left">
          ${weatherIconSvg(day.condition, day.precipitation_prob)}
          <div>
            <div class="row-label">${formatDayLabel(day.date, lang)}</div>
            <div class="status-note" style="margin-top:2px;">${localizeCondition(day.condition, lang)}</div>
          </div>
        </div>
        <div class="row-detail">
          <div><strong>${fmt(day.temp_max)}</strong> / ${fmt(day.temp_min)}</div>
          ${day.precipitation_prob != null ? `<div>${t(lang, "precipShort")} ${day.precipitation_prob}%</div>` : ""}
        </div>
      </div>
    `
    )
    .join("");

  container.innerHTML = `
    <section class="section">
      <div class="eyebrow"><span class="dot-accent"></span>${t(lang, "weekEyebrow")}</div>
      <h1 class="section-title">${week.city}</h1>
      <p class="section-sub">${t(lang, "weekSub")}</p>
      <div>${rows}</div>
    </section>
  `;
}