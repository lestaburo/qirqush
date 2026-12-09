export function getInitData() {
  return window.Telegram?.WebApp?.initData || "";
}

async function request(path, options = {}) {
  const headers = {
    "Content-Type": "application/json",
    "X-Telegram-Init-Data": getInitData(),
    ...(options.headers || {}),
  };

  const response = await fetch(path, {
    ...options,
    headers,
  });

  if (!response.ok) {
    let detail = `HTTP ${response.status}`;
    try {
      const data = await response.json();
      if (data?.detail) detail = data.detail;
    } catch (_) {
      // игнорируем ошибку парсинга json
    }
    throw new Error(detail);
  }

  return response.json();
}

export const api = {
  getUser: () => request("/api/user"),
  updateSettings: (payload) =>
    request("/api/user/settings", {
      method: "PATCH",
      body: JSON.stringify(payload),
    }),
  getNow: () => request("/api/weather/now"),
  getWeek: () => request("/api/weather/week"),
  sendFeedback: (logId, feedback) =>
    request("/api/feedback", {
      method: "POST",
      body: JSON.stringify({ log_id: logId, feedback }),
    }),
  sendBugReport: (message) =>
    request("/api/user/bug-report", {
      method: "POST",
      body: JSON.stringify({ message }),
    }),
  askAssistant: (question) =>
    request("/api/ask", {
      method: "POST",
      body: JSON.stringify({ question }),
    }),
};