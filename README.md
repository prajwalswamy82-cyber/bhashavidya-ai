# BhashaVidya AI

**AI-Powered Vernacular Pedagogy and Real-Time Translation Tool for Mother-Tongue-Based Primary Education (Grades 1–5)**

BhashaVidya AI is a full-stack, deploy-ready educational web application aligned with **NEP 2020** Mother-Tongue-Based Multilingual Education (MTB-MLE) principles. It enables primary-school teachers and students to translate classroom speech in real time, build culturally grounded bilingual lesson plans and worksheets, generate read-aloud bilingual stories, practice phonics flashcards, and monitor classroom mastery analytics.

---

## Core Modules

1. **Real-Time Classroom Translator & Live Captioning**
   - Supports **8 languages**: English, Kannada (`ಕನ್ನಡ`), Hindi (`हिन्दी`), Tamil (`தமிழ்`), Telugu (`తెలుగు`), Marathi (`मराठी`), Bengali (`বাংলা`), and Malayalam (`മലയാളം`).
   - Browser microphone Speech-to-Text (Web Speech API) + Text-to-Speech vernacular read-aloud.
   - REST (`POST /api/translate`) and real-time WebSocket (`WS /ws/translate`) streaming with **Classroom Projection Mode**, phonetic transliteration, child-friendly explanations (Grades 1–5), and key vocabulary chips.
2. **Vernacular Lesson & Worksheet Studio**
   - Generates structured MTB-MLE lesson plans with learning objectives, side-by-side mother-tongue and bridge-language concept explanations, local cultural analogies, hands-on classroom activities, bilingual vocabulary bridge tables, and 4-question formative quizzes.
   - Print-ready worksheet layout (`window.print()`) and SQLite persistence.
3. **Bilingual Story & Reading Comprehension Studio**
   - Creates short, age-appropriate stories with mother-tongue script, phonetic transliteration, bridge translation, per-paragraph audio read-aloud, and reading comprehension questions.
4. **Interactive Phonics & Picture Flashcards**
   - Pre-seeded with 18 multi-language primary flashcards across Nature, Science, Mathematics, and Everyday Life.
   - Includes audio pronunciation, mastery progress tracking, and custom flashcard creation.
5. **Classroom Analytics Dashboard**
   - Live SQLite-backed KPIs tracking translations, lessons, stories, flashcard mastery, language distribution, and student quiz accuracy.

---

## Dual-Mode AI Architecture

- **Live Generative AI Mode**: Add `GEMINI_API_KEY` (Google Gemini) or `OPENAI_API_KEY` (OpenAI) in `.env` for unrestricted generative translation, custom lesson authoring, and storytelling.
- **Built-in Vernacular Offline Mode (Zero-Config)**: Works immediately out of the box without any API key using the bundled MTB-MLE pedagogy engine, multi-language glossary, and curriculum templates.

---

## Quick Start (Local)

```bash
# 1. Unzip and enter the project directory
cd bhashavidya-ai

# 2. Create a virtual environment and install dependencies
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 3. (Optional) Configure AI API keys
cp .env.example .env

# 4. Run the application
python3 run.py
```

Open **http://localhost:8000** in your browser. Interactive Swagger API docs are available at **http://localhost:8000/docs**.

---

## Run with Docker

```bash
cp .env.example .env
docker compose up --build -d
```

---

## Cloud Deployment (Ready Out of the Box)

- **Render**: Push this repo to GitHub and create a new **Blueprint** using the included `render.yaml`.
- **Railway**: Connect your repo; Railway automatically detects `railway.json` and `Dockerfile`.
- **Google Cloud Run**:
  ```bash
  gcloud run deploy bhashavidya-ai --source . --region asia-south1 --allow-unauthenticated
  ```

---

## Automated Tests

```bash
python3 -m unittest discover -s tests -v
```

---

## API Endpoints Summary

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/health` | Service health & active AI mode |
| `GET` | `/api/config` | Supported languages, grades, and subjects |
| `POST` | `/api/translate` | Pedagogical real-time translation + transliteration |
| `WS` | `/ws/translate` | Live classroom WebSocket translation stream |
| `POST` | `/api/lessons/generate` | Generate & save MTB-MLE lesson plan + quiz |
| `GET` / `DELETE` | `/api/lessons`, `/api/lessons/{id}` | Retrieve or delete saved lessons |
| `POST` / `GET` | `/api/stories/generate`, `/api/stories` | Generate & list bilingual stories |
| `GET` / `POST` / `PATCH` | `/api/flashcards` | List, create, and update flashcard mastery |
| `POST` | `/api/quiz/submit` | Save student formative quiz attempt |
| `GET` | `/api/analytics` | Classroom metrics & language breakdown |
