/**
 * REST and WebSocket API client for BhashaVidya AI.
 */

const API = {
  async request(path, options = {}) {
    const res = await fetch(path, {
      headers: { "Content-Type": "application/json", ...(options.headers || {}) },
      ...options,
    });
    if (!res.ok) {
      let detail = `HTTP ${res.status}`;
      try {
        const err = await res.json();
        detail = err.detail || detail;
      } catch (_) {}
      throw new Error(detail);
    }
    return res.json();
  },

  getConfig() {
    return this.request("/api/config");
  },

  translate(payload) {
    return this.request("/api/translate", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  generateLesson(payload) {
    return this.request("/api/lessons/generate", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  listLessons() {
    return this.request("/api/lessons");
  },

  deleteLesson(id) {
    return this.request(`/api/lessons/${id}`, { method: "DELETE" });
  },

  generateStory(payload) {
    return this.request("/api/stories/generate", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  listStories() {
    return this.request("/api/stories");
  },

  listFlashcards(motherTongue = "all", category = "all") {
    const params = new URLSearchParams({ mother_tongue: motherTongue, category });
    return this.request(`/api/flashcards?${params.toString()}`);
  },

  createFlashcard(payload) {
    return this.request("/api/flashcards", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  updateFlashcardMastery(id, correct) {
    return this.request(`/api/flashcards/${id}/mastery`, {
      method: "PATCH",
      body: JSON.stringify({ correct }),
    });
  },

  submitQuiz(payload) {
    return this.request("/api/quiz/submit", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  getAnalytics() {
    return this.request("/api/analytics");
  },

  createTranslateSocket(onMessage, onStatus) {
    const proto = window.location.protocol === "https:" ? "wss:" : "ws:";
    const ws = new WebSocket(`${proto}//${window.location.host}/ws/translate`);
    ws.onopen = () => onStatus("Connected");
    ws.onclose = () => onStatus("Closed");
    ws.onerror = () => onStatus("Error");
    ws.onmessage = (evt) => {
      try {
        onMessage(JSON.parse(evt.data));
      } catch (_) {}
    };
    return ws;
  },
};
