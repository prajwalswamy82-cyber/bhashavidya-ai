"""SQLite database initialization, seeding, and CRUD operations."""

from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Generator, List, Optional

from backend.config import DATABASE_PATH


def _utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")


@contextmanager
def get_connection(db_path: Optional[Path] = None) -> Generator[sqlite3.Connection, None, None]:
    target = db_path or DATABASE_PATH
    target.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(target))
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


SEED_FLASHCARDS = [
    ("Nature", 1, "☀️", "Sun", "kn", "ಸೂರ್ಯ", "Sūrya", "ಸೂರ್ಯನು ನಮಗೆ ಬೆಳಕು ಮತ್ತು ಶಾಖವನ್ನು ನೀಡುತ್ತಾನೆ."),
    ("Nature", 1, "💧", "Water", "kn", "ನೀರು", "Nīru", "ಎಲ್ಲಾ ಜೀವಿಗಳಿಗೆ ಶುದ್ಧ ನೀರು ಅಗತ್ಯ."),
    ("Nature", 2, "🌱", "Plant", "kn", "ಸಸ್ಯ", "Sasya", "ಸಸ್ಯಗಳು ಸೂರ್ಯನ ಬೆಳಕಿನಲ್ಲಿ ಆಹಾರ ತಯಾರಿಸುತ್ತವೆ."),
    ("Science", 3, "🌍", "Earth", "kn", "ಭೂಮಿ", "Bhūmi", "ನಾವು ವಾಸಿಸುವ ಗ್ರಹ ಭೂಮಿ."),
    ("Mathematics", 2, "➕", "Addition", "kn", "ಸಂಕಲನ", "Sankalana", "ಎರಡು ಸಂಖ್ಯೆಗಳನ್ನು ಸೇರಿಸುವುದನ್ನು ಸಂಕಲನ ಎನ್ನುತ್ತಾರೆ."),
    ("Mathematics", 3, "🍕", "Fraction", "kn", "ಭಿನ್ನರಾಶಿ", "Bhinnarāśi", "ಪೂರ್ಣ ವಸ್ತುವಿನ ಸಮಾನ ಭಾಗವನ್ನು ಭಿನ್ನರಾಶಿ ಎನ್ನುತ್ತಾರೆ."),
    ("Nature", 1, "☀️", "Sun", "hi", "सूर्य", "Sūrya", "सूर्य हमें प्रकाश और गर्मी देता है।"),
    ("Nature", 1, "💧", "Water", "hi", "जल / पानी", "Jal / Pānī", "सभी जीवों को स्वच्छ जल की आवश्यकता होती है।"),
    ("Science", 3, "🌱", "Photosynthesis", "hi", "प्रकाश संश्लेषण", "Prakāś Sanśleṣaṇ", "पौधे प्रकाश संश्लेषण से अपना भोजन बनाते हैं।"),
    ("Mathematics", 2, "➕", "Addition", "hi", "जोड़", "Joḍ", "दो संख्याओं को मिलाना जोड़ कहलाता है।"),
    ("Nature", 1, "💧", "Water", "ta", "நீர்", "Nīr", "அனைத்து உயிரினங்களுக்கும் சுத்தமான நீர் அவசியம்."),
    ("Science", 2, "🌱", "Plant", "ta", "தாவரம்", "Tāvaram", "தாவரங்கள் சூரிய ஒளியில் உணவு தயாரிக்கின்றன."),
    ("Nature", 1, "☀️", "Sun", "te", "సూర్యుడు", "Sūryuḍu", "సూర్యుడు మనకు వెలుతురు మరియు వేడిని ఇస్తాడు."),
    ("Science", 2, "💧", "Water", "te", "నీరు", "Nīru", "మన ఆరోగ్యానికి స్వచ్ఛమైన నీరు అవసరం."),
    ("Nature", 1, "🌳", "Tree", "mr", "झाड", "Jhāḍ", "झाडे आपल्याला शुद्ध हवा आणि सावली देतात."),
    ("Science", 2, "💧", "Water", "bn", "জল", "Jol", "সব প্রাণীর বেঁচে থাকার জন্য বিশুদ্ধ জল প্রয়োজন।"),
    ("Nature", 1, "🌧️", "Rain", "ml", "മഴ", "Maḻa", "മഴ ഭൂമിയെ പച്ചപ്പുള്ളതാക്കുന്നു."),
    ("Everyday", 1, "📚", "Book", "kn", "ಪುಸ್ತಕ", "Pustaka", "ನಾನು ಪ್ರತಿದಿನ ಹೊಸ ಪುಸ್ತಕ ಓದುತ್ತೇನೆ."),
]


def init_db(db_path: Optional[Path] = None) -> None:
    """Create tables if needed and seed starter vernacular flashcards."""
    with get_connection(db_path) as conn:
        cur = conn.cursor()
        cur.executescript(
            """
            CREATE TABLE IF NOT EXISTS translation_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                source_text TEXT NOT NULL,
                source_lang TEXT NOT NULL,
                target_lang TEXT NOT NULL,
                grade_level INTEGER NOT NULL,
                translated_text TEXT NOT NULL,
                transliteration TEXT DEFAULT '',
                mode TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS lessons (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                topic TEXT NOT NULL,
                subject TEXT NOT NULL,
                grade_level INTEGER NOT NULL,
                instruction_lang TEXT NOT NULL,
                mother_tongue TEXT NOT NULL,
                payload_json TEXT NOT NULL,
                mode TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS stories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                theme TEXT NOT NULL,
                grade_level INTEGER NOT NULL,
                mother_tongue TEXT NOT NULL,
                bridge_lang TEXT NOT NULL,
                payload_json TEXT NOT NULL,
                mode TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS flashcards (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category TEXT NOT NULL,
                grade_level INTEGER NOT NULL,
                emoji TEXT NOT NULL,
                english_word TEXT NOT NULL,
                mother_tongue TEXT NOT NULL,
                vernacular_word TEXT NOT NULL,
                transliteration TEXT DEFAULT '',
                example_sentence TEXT DEFAULT '',
                mastery_score INTEGER DEFAULT 0,
                review_count INTEGER DEFAULT 0,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS quiz_attempts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_name TEXT NOT NULL,
                lesson_id INTEGER NOT NULL,
                score INTEGER NOT NULL,
                total_questions INTEGER NOT NULL,
                mother_tongue TEXT NOT NULL,
                grade_level INTEGER NOT NULL,
                created_at TEXT NOT NULL
            );
            """
        )

        count = cur.execute("SELECT COUNT(*) FROM flashcards").fetchone()[0]
        if count == 0:
            now = _utc_now()
            cur.executemany(
                """
                INSERT INTO flashcards (
                    category, grade_level, emoji, english_word,
                    mother_tongue, vernacular_word, transliteration,
                    example_sentence, mastery_score, review_count, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 0, 0, ?)
                """,
                [(*row, now) for row in SEED_FLASHCARDS],
            )


def log_translation(
    source_text: str,
    source_lang: str,
    target_lang: str,
    grade_level: int,
    translated_text: str,
    transliteration: str,
    mode: str,
    db_path: Optional[Path] = None,
) -> int:
    with get_connection(db_path) as conn:
        cur = conn.execute(
            """
            INSERT INTO translation_logs (
                source_text, source_lang, target_lang, grade_level,
                translated_text, transliteration, mode, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                source_text,
                source_lang,
                target_lang,
                grade_level,
                translated_text,
                transliteration,
                mode,
                _utc_now(),
            ),
        )
        return int(cur.lastrowid)


def save_lesson(
    topic: str,
    subject: str,
    grade_level: int,
    instruction_lang: str,
    mother_tongue: str,
    payload: Dict[str, Any],
    mode: str,
    db_path: Optional[Path] = None,
) -> Dict[str, Any]:
    created_at = _utc_now()
    with get_connection(db_path) as conn:
        cur = conn.execute(
            """
            INSERT INTO lessons (
                topic, subject, grade_level, instruction_lang,
                mother_tongue, payload_json, mode, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                topic,
                subject,
                grade_level,
                instruction_lang,
                mother_tongue,
                json.dumps(payload, ensure_ascii=False),
                mode,
                created_at,
            ),
        )
        lesson_id = int(cur.lastrowid)
    return {
        "id": lesson_id,
        "topic": topic,
        "subject": subject,
        "grade_level": grade_level,
        "instruction_lang": instruction_lang,
        "mother_tongue": mother_tongue,
        "mode": mode,
        "created_at": created_at,
        **payload,
    }


def list_lessons(limit: int = 30, db_path: Optional[Path] = None) -> List[Dict[str, Any]]:
    with get_connection(db_path) as conn:
        rows = conn.execute(
            "SELECT * FROM lessons ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
    results = []
    for row in rows:
        payload = json.loads(row["payload_json"])
        results.append(
            {
                "id": row["id"],
                "topic": row["topic"],
                "subject": row["subject"],
                "grade_level": row["grade_level"],
                "instruction_lang": row["instruction_lang"],
                "mother_tongue": row["mother_tongue"],
                "mode": row["mode"],
                "created_at": row["created_at"],
                **payload,
            }
        )
    return results


def get_lesson_by_id(lesson_id: int, db_path: Optional[Path] = None) -> Optional[Dict[str, Any]]:
    with get_connection(db_path) as conn:
        row = conn.execute("SELECT * FROM lessons WHERE id = ?", (lesson_id,)).fetchone()
    if not row:
        return None
    payload = json.loads(row["payload_json"])
    return {
        "id": row["id"],
        "topic": row["topic"],
        "subject": row["subject"],
        "grade_level": row["grade_level"],
        "instruction_lang": row["instruction_lang"],
        "mother_tongue": row["mother_tongue"],
        "mode": row["mode"],
        "created_at": row["created_at"],
        **payload,
    }


def delete_lesson_by_id(lesson_id: int, db_path: Optional[Path] = None) -> bool:
    with get_connection(db_path) as conn:
        cur = conn.execute("DELETE FROM lessons WHERE id = ?", (lesson_id,))
        return cur.rowcount > 0


def save_story(
    theme: str,
    grade_level: int,
    mother_tongue: str,
    bridge_lang: str,
    payload: Dict[str, Any],
    mode: str,
    db_path: Optional[Path] = None,
) -> Dict[str, Any]:
    created_at = _utc_now()
    with get_connection(db_path) as conn:
        cur = conn.execute(
            """
            INSERT INTO stories (
                theme, grade_level, mother_tongue, bridge_lang,
                payload_json, mode, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                theme,
                grade_level,
                mother_tongue,
                bridge_lang,
                json.dumps(payload, ensure_ascii=False),
                mode,
                created_at,
            ),
        )
        story_id = int(cur.lastrowid)
    return {
        "id": story_id,
        "theme": theme,
        "grade_level": grade_level,
        "mother_tongue": mother_tongue,
        "bridge_lang": bridge_lang,
        "mode": mode,
        "created_at": created_at,
        **payload,
    }


def list_stories(limit: int = 20, db_path: Optional[Path] = None) -> List[Dict[str, Any]]:
    with get_connection(db_path) as conn:
        rows = conn.execute(
            "SELECT * FROM stories ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
    results = []
    for row in rows:
        payload = json.loads(row["payload_json"])
        results.append(
            {
                "id": row["id"],
                "theme": row["theme"],
                "grade_level": row["grade_level"],
                "mother_tongue": row["mother_tongue"],
                "bridge_lang": row["bridge_lang"],
                "mode": row["mode"],
                "created_at": row["created_at"],
                **payload,
            }
        )
    return results


def list_flashcards(
    mother_tongue: Optional[str] = None,
    category: Optional[str] = None,
    db_path: Optional[Path] = None,
) -> List[Dict[str, Any]]:
    query = "SELECT * FROM flashcards WHERE 1=1"
    params: List[Any] = []
    if mother_tongue and mother_tongue != "all":
        query += " AND mother_tongue = ?"
        params.append(mother_tongue)
    if category and category != "all":
        query += " AND category = ?"
        params.append(category)
    query += " ORDER BY id DESC"
    with get_connection(db_path) as conn:
        rows = conn.execute(query, params).fetchall()
    return [dict(row) for row in rows]


def create_flashcard(data: Dict[str, Any], db_path: Optional[Path] = None) -> Dict[str, Any]:
    created_at = _utc_now()
    with get_connection(db_path) as conn:
        cur = conn.execute(
            """
            INSERT INTO flashcards (
                category, grade_level, emoji, english_word,
                mother_tongue, vernacular_word, transliteration,
                example_sentence, mastery_score, review_count, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 0, 0, ?)
            """,
            (
                data["category"],
                data["grade_level"],
                data["emoji"],
                data["english_word"],
                data["mother_tongue"],
                data["vernacular_word"],
                data.get("transliteration", ""),
                data.get("example_sentence", ""),
                created_at,
            ),
        )
        card_id = int(cur.lastrowid)
        row = conn.execute("SELECT * FROM flashcards WHERE id = ?", (card_id,)).fetchone()
    return dict(row)


def update_flashcard_mastery(
    card_id: int, correct: bool, db_path: Optional[Path] = None
) -> Optional[Dict[str, Any]]:
    with get_connection(db_path) as conn:
        row = conn.execute("SELECT * FROM flashcards WHERE id = ?", (card_id,)).fetchone()
        if not row:
            return None
        current_score = int(row["mastery_score"])
        new_score = min(100, current_score + 25) if correct else max(0, current_score - 15)
        new_reviews = int(row["review_count"]) + 1
        conn.execute(
            "UPDATE flashcards SET mastery_score = ?, review_count = ? WHERE id = ?",
            (new_score, new_reviews, card_id),
        )
        updated = conn.execute("SELECT * FROM flashcards WHERE id = ?", (card_id,)).fetchone()
    return dict(updated)


def record_quiz_attempt(data: Dict[str, Any], db_path: Optional[Path] = None) -> Dict[str, Any]:
    created_at = _utc_now()
    with get_connection(db_path) as conn:
        cur = conn.execute(
            """
            INSERT INTO quiz_attempts (
                student_name, lesson_id, score, total_questions,
                mother_tongue, grade_level, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                data["student_name"],
                data["lesson_id"],
                data["score"],
                data["total_questions"],
                data["mother_tongue"],
                data["grade_level"],
                created_at,
            ),
        )
        attempt_id = int(cur.lastrowid)
    return {"id": attempt_id, "created_at": created_at, **data}


def get_analytics(db_path: Optional[Path] = None) -> Dict[str, Any]:
    with get_connection(db_path) as conn:
        total_lessons = conn.execute("SELECT COUNT(*) FROM lessons").fetchone()[0]
        total_translations = conn.execute("SELECT COUNT(*) FROM translation_logs").fetchone()[0]
        total_stories = conn.execute("SELECT COUNT(*) FROM stories").fetchone()[0]
        total_flashcards = conn.execute("SELECT COUNT(*) FROM flashcards").fetchone()[0]
        mastered_flashcards = conn.execute(
            "SELECT COUNT(*) FROM flashcards WHERE mastery_score >= 75"
        ).fetchone()[0]
        quiz_rows = conn.execute(
            "SELECT * FROM quiz_attempts ORDER BY id DESC LIMIT 10"
        ).fetchall()
        quiz_stats = conn.execute(
            "SELECT COUNT(*) as cnt, SUM(score) as total_score, SUM(total_questions) as total_q FROM quiz_attempts"
        ).fetchone()
        lang_rows = conn.execute(
            """
            SELECT target_lang as lang, COUNT(*) as count
            FROM translation_logs
            GROUP BY target_lang
            ORDER BY count DESC
            """
        ).fetchall()
        recent_translations = conn.execute(
            """
            SELECT id, source_text, source_lang, target_lang, translated_text, grade_level, mode, created_at
            FROM translation_logs
            ORDER BY id DESC
            LIMIT 8
            """
        ).fetchall()

    quiz_attempts = int(quiz_stats["cnt"] or 0)
    total_q = int(quiz_stats["total_q"] or 0)
    total_score = int(quiz_stats["total_score"] or 0)
    avg_accuracy = round((total_score / total_q) * 100, 1) if total_q > 0 else 0.0

    return {
        "total_lessons": int(total_lessons),
        "total_translations": int(total_translations),
        "total_stories": int(total_stories),
        "total_flashcards": int(total_flashcards),
        "mastered_flashcards": int(mastered_flashcards),
        "quiz_attempts": quiz_attempts,
        "average_quiz_accuracy": avg_accuracy,
        "language_breakdown": [dict(r) for r in lang_rows],
        "recent_translations": [dict(r) for r in recent_translations],
        "recent_quiz_attempts": [dict(r) for r in quiz_rows],
    }
