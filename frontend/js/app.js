/**
 * Main SPA controller for BhashaVidya AI.
 */

const state = {
  languages: [],
  subjects: [],
  aiMode: "offline_demo",
  lastTranslation: null,
  activeLesson: null,
  ws: null,
};

function showToast(message) {
  const el = document.getElementById("toast");
  el.textContent = message;
  el.classList.remove("hidden");
  clearTimeout(window.__toastTimer);
  window.__toastTimer = setTimeout(() => el.classList.add("hidden"), 3000);
}

function escapeHtml(str) {
  return String(str ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function getLangMeta(code) {
  return (
    state.languages.find((l) => l.code === code) || {
      code,
      name: code.toUpperCase(),
      native_name: code.toUpperCase(),
      speech_code: "en-IN",
    }
  );
}

function populateSelect(selectId, items, defaultVal, includeAll = false) {
  const sel = document.getElementById(selectId);
  if (!sel) return;
  sel.innerHTML = "";
  if (includeAll) {
    const opt = document.createElement("option");
    opt.value = "all";
    opt.textContent = "All Languages";
    sel.appendChild(opt);
  }
  items.forEach((item) => {
    const opt = document.createElement("option");
    opt.value = item.code ?? item;
    opt.textContent = item.name ? `${item.name} (${item.native_name})` : item;
    if (opt.value === defaultVal) opt.selected = true;
    sel.appendChild(opt);
  });
}

/* ---------- Tabs ---------- */
function setupTabs() {
  document.querySelectorAll(".tab-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      const target = btn.dataset.tab;
      document.querySelectorAll(".tab-btn").forEach((b) => {
        b.classList.toggle("active", b === btn);
        b.setAttribute("aria-selected", b === btn ? "true" : "false");
      });
      document.querySelectorAll(".tab-panel").forEach((panel) => {
        panel.classList.toggle("active", panel.id === `tab-${target}`);
      });
      if (target === "flashcards") loadFlashcards();
      if (target === "analytics") loadAnalytics();
      if (target === "lessons") loadSavedLessons();
      if (target === "stories") loadSavedStories();
    });
  });
}

/* ---------- Translator ---------- */
function renderTranslation(res) {
  state.lastTranslation = res;
  document.getElementById("trOutputMain").textContent = res.translated_text;
  document.getElementById("trTransliteration").textContent = res.transliteration
    ? `Phonetic guide: ${res.transliteration}`
    : "";

  const exp = document.getElementById("trExplanation");
  if (res.child_friendly_explanation) {
    exp.textContent = res.child_friendly_explanation;
    exp.classList.remove("hidden");
  } else {
    exp.classList.add("hidden");
  }

  const tip = document.getElementById("trPronunciation");
  if (res.pronunciation_tip) {
    tip.textContent = `🗣️ Teacher Tip: ${res.pronunciation_tip}`;
    tip.classList.remove("hidden");
  } else {
    tip.classList.add("hidden");
  }

  const vocabWrap = document.getElementById("trVocabWrap");
  if (res.key_vocabulary && res.key_vocabulary.length > 0) {
    vocabWrap.innerHTML = res.key_vocabulary
      .map(
        (v) => `
        <div class="vocab-chip">
          <strong>${escapeHtml(v.term)}</strong> → ${escapeHtml(v.mother_tongue)}
          ${v.transliteration ? `<span class="muted">(${escapeHtml(v.transliteration)})</span>` : ""}
        </div>`
      )
      .join("");
    vocabWrap.classList.remove("hidden");
  } else {
    vocabWrap.classList.add("hidden");
  }

  document.getElementById("speakOutputBtn").disabled = false;
  document.getElementById("copyOutputBtn").disabled = false;
}

async function handleTranslateREST() {
  const text = document.getElementById("trInputText").value.trim();
  if (!text) return showToast("Please enter or speak classroom text first.");

  const btn = document.getElementById("translateBtn");
  btn.disabled = true;
  btn.textContent = "Translating...";
  try {
    const res = await API.translate({
      text,
      source_lang: document.getElementById("trSourceLang").value,
      target_lang: document.getElementById("trTargetLang").value,
      grade_level: Number(document.getElementById("trGrade").value),
      simplify_for_kids: document.getElementById("trSimplify").checked,
    });
    renderTranslation(res);
  } catch (err) {
    showToast(`Translation failed: ${err.message}`);
  } finally {
    btn.disabled = false;
    btn.textContent = "Translate & Adapt";
  }
}

function handleTranslateWS() {
  const text = document.getElementById("trInputText").value.trim();
  if (!text) return showToast("Enter text to stream over WebSocket.");
  const badge = document.getElementById("wsStatusBadge");

  const sendPayload = () => {
    state.ws.send(
      JSON.stringify({
        text,
        source_lang: document.getElementById("trSourceLang").value,
        target_lang: document.getElementById("trTargetLang").value,
        grade_level: Number(document.getElementById("trGrade").value),
        simplify_for_kids: document.getElementById("trSimplify").checked,
      })
    );
  };

  if (!state.ws || state.ws.readyState !== WebSocket.OPEN) {
    state.ws = API.createTranslateSocket(
      (data) => {
        if (data.error) return showToast(data.error);
        renderTranslation(data);
        showToast("Live WebSocket caption updated");
      },
      (status) => {
        badge.textContent = `WebSocket: ${status}`;
        if (status === "Connected") sendPayload();
      }
    );
  } else {
    sendPayload();
  }
}

function setupTranslator() {
  document.getElementById("translateBtn").addEventListener("click", handleTranslateREST);
  document.getElementById("wsStreamBtn").addEventListener("click", handleTranslateWS);

  document.getElementById("swapLangBtn").addEventListener("click", () => {
    const src = document.getElementById("trSourceLang");
    const tgt = document.getElementById("trTargetLang");
    const temp = src.value;
    src.value = tgt.value;
    tgt.value = temp;
  });

  document.querySelectorAll(".chip-btn").forEach((chip) => {
    chip.addEventListener("click", () => {
      document.getElementById("trInputText").value = chip.dataset.phrase;
      handleTranslateREST();
    });
  });

  document.getElementById("liveProjectionToggle").addEventListener("change", (e) => {
    document
      .getElementById("translatorGrid")
      .classList.toggle("projection-mode", e.target.checked);
  });

  document.getElementById("micBtn").addEventListener("click", () => {
    const srcCode = document.getElementById("trSourceLang").value;
    const langMeta = getLangMeta(srcCode);
    const micBtn = document.getElementById("micBtn");

    SpeechHelper.startListening(
      langMeta.speech_code,
      (transcript, isFinal) => {
        document.getElementById("trInputText").value = transcript;
        if (isFinal) handleTranslateREST();
      },
      (status) => {
        if (status === "unsupported") {
          showToast("Voice input requires Chrome, Edge, or a Web Speech-enabled browser.");
        } else if (status === "listening") {
          micBtn.textContent = "⏹️ Listening...";
        } else {
          micBtn.textContent = "🎤 Start Voice";
        }
      }
    );
  });

  document.getElementById("speakOutputBtn").addEventListener("click", () => {
    if (!state.lastTranslation) return;
    const tgtMeta = getLangMeta(state.lastTranslation.target_lang);
    const ok = SpeechHelper.speak(state.lastTranslation.translated_text, tgtMeta.speech_code);
    if (!ok) showToast("Text-to-Speech is not supported in this browser.");
  });

  document.getElementById("copyOutputBtn").addEventListener("click", async () => {
    if (!state.lastTranslation) return;
    await navigator.clipboard.writeText(state.lastTranslation.translated_text);
    showToast("Translated text copied!");
  });
}

/* ---------- Lesson Studio ---------- */
function renderLesson(lesson) {
  state.activeLesson = lesson;
  document.getElementById("printLessonBtn").classList.remove("hidden");
  const mtMeta = getLangMeta(lesson.mother_tongue);
  const instMeta = getLangMeta(lesson.instruction_lang);

  const quizHtml =
    lesson.quiz && lesson.quiz.length
      ? `
      <div class="lesson-section">
        <h4>📝 Formative Assessment Quiz</h4>
        <div class="field-group no-print" style="max-width:280px;margin-bottom:12px;">
          <label for="quizStudentName">Student Name (for Analytics)</label>
          <input id="quizStudentName" type="text" value="Aarav (Grade ${lesson.grade_level})" />
        </div>
        <div id="lessonQuizContainer">
          ${lesson.quiz
            .map(
              (q, idx) => `
              <div class="quiz-card" data-qidx="${idx}">
                <strong>Q${idx + 1}. ${escapeHtml(q.question)}</strong>
                ${q.mother_tongue_question ? `<div class="muted">${escapeHtml(q.mother_tongue_question)}</div>` : ""}
                <div style="margin-top:8px;">
                  ${q.options
                    .map(
                      (opt, oIdx) => `
                      <label class="quiz-option">
                        <input type="radio" name="quiz_q_${idx}" value="${oIdx}" />
                        ${escapeHtml(opt)}
                      </label>`
                    )
                    .join("")}
                </div>
              </div>`
            )
            .join("")}
        </div>
        <button id="submitQuizBtn" class="btn btn-secondary no-print">Check Answers &amp; Save Score</button>
        <div id="quizResultBox" class="explanation-box hidden"></div>
      </div>`
      : "";

  document.getElementById("lessonDisplay").innerHTML = `
    <div class="card-title-row">
      <div>
        <span class="badge badge-subtle">Grade ${lesson.grade_level} • ${escapeHtml(lesson.subject)}</span>
        <span class="badge badge-neutral">${escapeHtml(lesson.mode)}</span>
      </div>
      <button class="btn btn-outline btn-sm no-print" id="speakLessonMtBtn">🔊 Read Mother-Tongue Concept</button>
    </div>
    <h2 style="margin:8px 0 4px;color:var(--primary);">${escapeHtml(lesson.title)}</h2>
    <p class="muted" style="margin-top:0;">${escapeHtml(lesson.bilingual_title)}</p>

    <div class="lesson-section">
      <h4>🎯 Learning Objectives</h4>
      <ul>${lesson.objectives.map((o) => `<li>${escapeHtml(o)}</li>`).join("")}</ul>
    </div>

    <div class="lesson-section">
      <h4>🗣️ Bilingual Concept Explanation</h4>
      <div class="bilingual-grid">
        <div class="bilingual-box">
          <strong>${escapeHtml(mtMeta.name)} (${escapeHtml(mtMeta.native_name)}) — Mother Tongue</strong>
          <p>${escapeHtml(lesson.concept_explanation_mother_tongue)}</p>
        </div>
        <div class="bilingual-box">
          <strong>${escapeHtml(instMeta.name)} — Bridge Language</strong>
          <p>${escapeHtml(lesson.concept_explanation_bridge)}</p>
        </div>
      </div>
    </div>

    <div class="lesson-section">
      <h4>🌾 Culturally Grounded Local Analogy</h4>
      <p>${escapeHtml(lesson.local_analogy)}</p>
    </div>

    <div class="lesson-section">
      <h4>🧩 Hands-On Classroom Activity</h4>
      <p>${escapeHtml(lesson.classroom_activity)}</p>
    </div>

    <div class="lesson-section">
      <h4>🔤 Bilingual Vocabulary Bridge</h4>
      <div class="table-scroll">
        <table class="data-table">
          <thead>
            <tr>
              <th>Term</th>
              <th>${escapeHtml(mtMeta.name)} (${escapeHtml(mtMeta.native_name)})</th>
              <th>Pronunciation</th>
              <th>Meaning &amp; Usage</th>
            </tr>
          </thead>
          <tbody>
            ${lesson.vocabulary_bridge
              .map(
                (v) => `
                <tr>
                  <td><strong>${escapeHtml(v.term)}</strong></td>
                  <td>${escapeHtml(v.mother_tongue)}</td>
                  <td><em>${escapeHtml(v.transliteration)}</em></td>
                  <td>${escapeHtml(v.meaning)}</td>
                </tr>`
              )
              .join("")}
          </tbody>
        </table>
      </div>
    </div>

    <div class="lesson-section">
      <h4>📜 NEP 2020 Alignment</h4>
      <p class="muted">${escapeHtml(lesson.nep_2020_alignment)}</p>
    </div>

    ${quizHtml}
  `;

  document.getElementById("speakLessonMtBtn")?.addEventListener("click", () => {
    SpeechHelper.speak(lesson.concept_explanation_mother_tongue, mtMeta.speech_code);
  });

  document.getElementById("submitQuizBtn")?.addEventListener("click", async () => {
    let score = 0;
    lesson.quiz.forEach((q, idx) => {
      const checked = document.querySelector(`input[name="quiz_q_${idx}"]:checked`);
      if (checked && Number(checked.value) === q.answer_index) score += 1;
    });
    const studentName =
      document.getElementById("quizStudentName").value.trim() || "Student";
    try {
      await API.submitQuiz({
        student_name: studentName,
        lesson_id: lesson.id,
        score,
        total_questions: lesson.quiz.length,
        mother_tongue: lesson.mother_tongue,
        grade_level: lesson.grade_level,
      });
      const resBox = document.getElementById("quizResultBox");
      resBox.textContent = `🎉 ${studentName} scored ${score} / ${lesson.quiz.length} (${Math.round(
        (score / lesson.quiz.length) * 100
      )}%) — Saved to Classroom Analytics!`;
      resBox.classList.remove("hidden");
      showToast("Quiz score recorded!");
    } catch (err) {
      showToast(`Could not save quiz: ${err.message}`);
    }
  });
}

async function loadSavedLessons() {
  const container = document.getElementById("savedLessonsList");
  try {
    const lessons = await API.listLessons();
    if (!lessons.length) {
      container.innerHTML = `<p class="muted">No lessons generated yet.</p>`;
      return;
    }
    container.innerHTML = "";
    lessons.forEach((lesson) => {
      const div = document.createElement("div");
      div.className = "saved-item";
      div.innerHTML = `
        <div>
          <strong>${escapeHtml(lesson.topic)}</strong>
          <small>Grade ${lesson.grade_level} • ${escapeHtml(getLangMeta(lesson.mother_tongue).name)}</small>
        </div>
        <button class="btn btn-outline btn-sm" title="Delete">✕</button>
      `;
      div.addEventListener("click", (e) => {
        if (e.target.tagName === "BUTTON") return;
        renderLesson(lesson);
      });
      div.querySelector("button").addEventListener("click", async () => {
        await API.deleteLesson(lesson.id);
        showToast("Lesson deleted");
        loadSavedLessons();
      });
      container.appendChild(div);
    });
  } catch (err) {
    container.innerHTML = `<p class="muted">Error loading lessons.</p>`;
  }
}

function setupLessonStudio() {
  document.getElementById("lessonForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const btn = document.getElementById("generateLessonBtn");
    btn.disabled = true;
    btn.textContent = "Generating...";
    try {
      const lesson = await API.generateLesson({
        topic: document.getElementById("lessonTopic").value.trim(),
        subject: document.getElementById("lessonSubject").value,
        grade_level: Number(document.getElementById("lessonGrade").value),
        instruction_lang: document.getElementById("lessonInstLang").value,
        mother_tongue: document.getElementById("lessonMotherTongue").value,
        include_quiz: document.getElementById("lessonIncludeQuiz").checked,
      });
      renderLesson(lesson);
      loadSavedLessons();
      showToast("Vernacular lesson plan created!");
    } catch (err) {
      showToast(`Failed to generate lesson: ${err.message}`);
    } finally {
      btn.disabled = false;
      btn.textContent = "✨ Generate Lesson Plan";
    }
  });

  document.getElementById("printLessonBtn").addEventListener("click", () => window.print());
}

/* ---------- Bilingual Story Builder ---------- */
function renderStory(story) {
  const mtMeta = getLangMeta(story.mother_tongue);
  document.getElementById("storyDisplay").innerHTML = `
    <span class="badge badge-subtle">Grade ${story.grade_level} • ${escapeHtml(mtMeta.name)}</span>
    <span class="badge badge-neutral">${escapeHtml(story.mode)}</span>
    <h2 style="margin:8px 0 4px;color:var(--primary);">${escapeHtml(story.title)}</h2>
    <p class="muted" style="margin-top:0;">${escapeHtml(story.bilingual_title)}</p>

    <div style="margin-top:16px;">
      ${story.paragraphs
        .map(
          (p, i) => `
          <div class="story-para-card">
            <div class="card-title-row">
              <strong>Part ${i + 1}</strong>
              <button class="btn btn-outline btn-sm story-speak-btn" data-idx="${i}">🔊 Read Aloud</button>
            </div>
            <p class="story-mt">${escapeHtml(p.mother_tongue_text)}</p>
            <p class="story-tr">${escapeHtml(p.transliteration)}</p>
            <p style="margin:0;">${escapeHtml(p.bridge_text)}</p>
          </div>`
        )
        .join("")}
    </div>

    <div class="explanation-box">
      <strong>🌟 Story Moral:</strong> ${escapeHtml(story.moral)}
    </div>

    <div class="lesson-section">
      <h4>💬 Reading Comprehension Questions</h4>
      <ol>${story.comprehension_questions.map((q) => `<li>${escapeHtml(q)}</li>`).join("")}</ol>
    </div>
  `;

  document.querySelectorAll(".story-speak-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      const idx = Number(btn.dataset.idx);
      SpeechHelper.speak(story.paragraphs[idx].mother_tongue_text, mtMeta.speech_code);
    });
  });
}

async function loadSavedStories() {
  const container = document.getElementById("savedStoriesList");
  try {
    const stories = await API.listStories();
    if (!stories.length) {
      container.innerHTML = `<p class="muted">No stories generated yet.</p>`;
      return;
    }
    container.innerHTML = "";
    stories.forEach((story) => {
      const div = document.createElement("div");
      div.className = "saved-item";
      div.innerHTML = `
        <div>
          <strong>${escapeHtml(story.title)}</strong>
          <small>Grade ${story.grade_level} • ${escapeHtml(getLangMeta(story.mother_tongue).name)}</small>
        </div>
      `;
      div.addEventListener("click", () => renderStory(story));
      container.appendChild(div);
    });
  } catch (_) {}
}

function setupStoryBuilder() {
  document.getElementById("storyForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const btn = document.getElementById("generateStoryBtn");
    btn.disabled = true;
    btn.textContent = "Writing Story...";
    try {
      const story = await API.generateStory({
        theme: document.getElementById("storyTheme").value.trim(),
        grade_level: Number(document.getElementById("storyGrade").value),
        mother_tongue: document.getElementById("storyMotherTongue").value,
        bridge_lang: document.getElementById("storyBridgeLang").value,
        moral_focus: document.getElementById("storyMoral").value.trim() || "Kindness",
      });
      renderStory(story);
      loadSavedStories();
      showToast("Bilingual story generated!");
    } catch (err) {
      showToast(`Story error: ${err.message}`);
    } finally {
      btn.disabled = false;
      btn.textContent = "📖 Create Story";
    }
  });
}

/* ---------- Flashcards ---------- */
async function loadFlashcards() {
  const lang = document.getElementById("fcLangFilter").value || "all";
  const cat = document.getElementById("fcCategoryFilter").value || "all";
  const grid = document.getElementById("flashcardsGrid");
  try {
    const cards = await API.listFlashcards(lang, cat);
    if (!cards.length) {
      grid.innerHTML = `<div class="card"><p class="muted">No flashcards match this filter. Try adding one!</p></div>`;
      return;
    }
    grid.innerHTML = "";
    cards.forEach((card) => {
      const langMeta = getLangMeta(card.mother_tongue);
      const el = document.createElement("div");
      el.className = "flashcard";
      el.innerHTML = `
        <div>
          <div class="fc-top">
            <span class="fc-emoji">${escapeHtml(card.emoji)}</span>
            <span class="badge badge-subtle">${escapeHtml(langMeta.name)} • Gr ${card.grade_level}</span>
          </div>
          <div class="fc-word">${escapeHtml(card.vernacular_word)}</div>
          <div class="fc-english">${escapeHtml(card.english_word)}</div>
          <div class="fc-tr">${escapeHtml(card.transliteration)}</div>
          <p class="muted" style="margin:8px 0 0;font-size:0.84rem;">${escapeHtml(card.example_sentence)}</p>
        </div>
        <div>
          <div class="bar-meta"><span>Mastery</span><strong>${card.mastery_score}%</strong></div>
          <div class="progress-track"><div class="progress-fill" style="width:${card.mastery_score}%"></div></div>
          <div class="btn-group" style="margin-top:10px;">
            <button class="btn btn-outline btn-sm fc-speak">🔊</button>
            <button class="btn btn-primary btn-sm fc-know">✓ Know</button>
            <button class="btn btn-outline btn-sm fc-retry">↺ Retry</button>
          </div>
        </div>
      `;
      el.querySelector(".fc-speak").addEventListener("click", () => {
        SpeechHelper.speak(card.vernacular_word, langMeta.speech_code);
      });
      el.querySelector(".fc-know").addEventListener("click", async () => {
        await API.updateFlashcardMastery(card.id, true);
        loadFlashcards();
      });
      el.querySelector(".fc-retry").addEventListener("click", async () => {
        await API.updateFlashcardMastery(card.id, false);
        loadFlashcards();
      });
      grid.appendChild(el);
    });
  } catch (err) {
    grid.innerHTML = `<p class="muted">Failed to load flashcards.</p>`;
  }
}

function setupFlashcards() {
  document.getElementById("fcLangFilter").addEventListener("change", loadFlashcards);
  document.getElementById("fcCategoryFilter").addEventListener("change", loadFlashcards);
  const form = document.getElementById("addFlashcardForm");
  document.getElementById("toggleAddCardBtn").addEventListener("click", () => {
    form.classList.toggle("hidden");
  });
  document.getElementById("cancelAddCardBtn").addEventListener("click", () => {
    form.classList.add("hidden");
  });
  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    try {
      await API.createFlashcard({
        emoji: document.getElementById("fcEmoji").value.trim() || "📘",
        english_word: document.getElementById("fcEnglish").value.trim(),
        mother_tongue: document.getElementById("fcNewLang").value,
        category: document.getElementById("fcNewCategory").value,
        grade_level: 2,
        vernacular_word: document.getElementById("fcVernacular").value.trim(),
        transliteration: document.getElementById("fcTranslit").value.trim(),
        example_sentence: document.getElementById("fcExample").value.trim(),
      });
      form.reset();
      form.classList.add("hidden");
      showToast("Custom flashcard added!");
      loadFlashcards();
    } catch (err) {
      showToast(`Error: ${err.message}`);
    }
  });
}

/* ---------- Analytics ---------- */
async function loadAnalytics() {
  try {
    const data = await API.getAnalytics();
    document.getElementById("analyticsKpis").innerHTML = [
      ["Translations Run", data.total_translations],
      ["Lessons Built", data.total_lessons],
      ["Stories Created", data.total_stories],
      ["Flashcards Mastered", `${data.mastered_flashcards} / ${data.total_flashcards}`],
      ["Avg Quiz Accuracy", `${data.average_quiz_accuracy}%`],
    ]
      .map(
        ([label, value]) => `
        <div class="kpi-card">
          <div class="kpi-label">${label}</div>
          <div class="kpi-value">${value}</div>
        </div>`
      )
      .join("");

    const langContainer = document.getElementById("langBreakdownList");
    if (!data.language_breakdown.length) {
      langContainer.innerHTML = `<p class="muted">Run a translation to populate language stats.</p>`;
    } else {
      const maxCount = Math.max(...data.language_breakdown.map((r) => r.count), 1);
      langContainer.innerHTML = data.language_breakdown
        .map((row) => {
          const meta = getLangMeta(row.lang);
          const pct = Math.round((row.count / maxCount) * 100);
          return `
            <div class="bar-row">
              <div class="bar-meta">
                <span>${escapeHtml(meta.name)} (${escapeHtml(meta.native_name)})</span>
                <strong>${row.count}</strong>
              </div>
              <div class="progress-track"><div class="progress-fill" style="width:${pct}%"></div></div>
            </div>`;
        })
        .join("");
    }

    const quizzesEl = document.getElementById("recentQuizzesList");
    if (!data.recent_quiz_attempts.length) {
      quizzesEl.innerHTML = `<p class="muted">No quiz attempts recorded yet.</p>`;
    } else {
      quizzesEl.innerHTML = `
        <table class="data-table">
          <thead><tr><th>Student</th><th>Score</th><th>Language</th></tr></thead>
          <tbody>
            ${data.recent_quiz_attempts
              .map(
                (q) => `
                <tr>
                  <td>${escapeHtml(q.student_name)}</td>
                  <td><strong>${q.score}/${q.total_questions}</strong></td>
                  <td>${escapeHtml(getLangMeta(q.mother_tongue).name)}</td>
                </tr>`
              )
              .join("")}
          </tbody>
        </table>`;
    }

    const trTable = document.getElementById("recentTranslationsTable");
    if (!data.recent_translations.length) {
      trTable.innerHTML = `<p class="muted">No translation logs yet.</p>`;
    } else {
      trTable.innerHTML = `
        <table class="data-table">
          <thead><tr><th>Input</th><th>Mother-Tongue Output</th><th>Pair</th><th>Grade</th></tr></thead>
          <tbody>
            ${data.recent_translations
              .map(
                (t) => `
                <tr>
                  <td>${escapeHtml(t.source_text)}</td>
                  <td><strong>${escapeHtml(t.translated_text)}</strong></td>
                  <td>${escapeHtml(t.source_lang.toUpperCase())} → ${escapeHtml(t.target_lang.toUpperCase())}</td>
                  <td>Gr ${t.grade_level}</td>
                </tr>`
              )
              .join("")}
          </tbody>
        </table>`;
    }
  } catch (err) {
    showToast("Could not refresh analytics.");
  }
}

/* ---------- Init ---------- */
async function bootstrap() {
  try {
    const cfg = await API.getConfig();
    state.languages = cfg.languages;
    state.subjects = cfg.subjects;
    state.aiMode = cfg.ai_mode;

    const badge = document.getElementById("aiModeBadge");
    if (cfg.ai_mode === "offline_demo") {
      badge.textContent = "Engine: Built-in Vernacular Mode (Add API Key for LLM)";
      badge.className = "badge badge-neutral";
    } else {
      badge.textContent = `AI Engine: ${cfg.ai_mode.toUpperCase()} Live`;
      badge.className = "badge badge-live";
    }

    populateSelect("trSourceLang", cfg.languages, "en");
    populateSelect("trTargetLang", cfg.languages, "kn");
    populateSelect("lessonSubject", cfg.subjects, "Science");
    populateSelect("lessonMotherTongue", cfg.languages, "kn");
    populateSelect("lessonInstLang", cfg.languages, "en");
    populateSelect("storyMotherTongue", cfg.languages, "kn");
    populateSelect("storyBridgeLang", cfg.languages, "en");
    populateSelect("fcLangFilter", cfg.languages, "all", true);
    populateSelect("fcNewLang", cfg.languages, "kn");

    setupTabs();
    setupTranslator();
    setupLessonStudio();
    setupStoryBuilder();
    setupFlashcards();
    document.getElementById("refreshAnalyticsBtn").addEventListener("click", loadAnalytics);
  } catch (err) {
    showToast(`Initialization failed: ${err.message}`);
  }
}

document.addEventListener("DOMContentLoaded", bootstrap);
