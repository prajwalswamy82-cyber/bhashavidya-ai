"""FastAPI application for BhashaVidya AI - Vernacular Pedagogy & Real-Time Translation."""

from __future__ import annotations

from contextlib import asynccontextmanager
from typing import Any, Dict, List, Optional

from fastapi import FastAPI, HTTPException, Query, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from backend.config import (
    FRONTEND_DIR,
    SUPPORTED_LANGUAGES,
    SUPPORTED_SUBJECTS,
    get_active_ai_mode,
)
from backend.database import (
    create_flashcard,
    delete_lesson_by_id,
    get_analytics,
    get_lesson_by_id,
    init_db,
    list_flashcards,
    list_lessons,
    list_stories,
    log_translation,
    record_quiz_attempt,
    save_lesson,
    save_story,
    update_flashcard_mastery,
)
from backend.models import (
    AnalyticsResponse,
    FlashcardCreateRequest,
    FlashcardMasteryUpdate,
    LessonGenerateRequest,
    LessonResponse,
    QuizSubmitRequest,
    StoryGenerateRequest,
    StoryResponse,
    TranslateRequest,
    TranslateResponse,
)
from backend.services.ai_provider import (
    generate_bilingual_story,
    generate_vernacular_lesson,
    translate_pedagogical_text,
)


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    yield


# Ensure SQLite schema is initialized across all FastAPI/ASGI versions
init_db()

app = FastAPI(
    title="BhashaVidya AI",
    description=(
        "AI-Powered Vernacular Pedagogy and Real-Time Translation Tool for "
        "Mother-Tongue-Based Primary Education (NEP 2020 MTB-MLE)."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
async def health_check() -> Dict[str, Any]:
    return {
        "status": "ok",
        "service": "BhashaVidya AI",
        "ai_mode": get_active_ai_mode(),
        "supported_languages_count": len(SUPPORTED_LANGUAGES),
    }


@app.get("/api/config")
async def get_app_config() -> Dict[str, Any]:
    return {
        "ai_mode": get_active_ai_mode(),
        "languages": list(SUPPORTED_LANGUAGES.values()),
        "subjects": SUPPORTED_SUBJECTS,
        "grades": [1, 2, 3, 4, 5],
    }


@app.post("/api/translate", response_model=TranslateResponse)
async def translate_text(req: TranslateRequest) -> TranslateResponse:
    if req.source_lang not in SUPPORTED_LANGUAGES or req.target_lang not in SUPPORTED_LANGUAGES:
        raise HTTPException(status_code=400, detail="Unsupported language code.")

    result = await translate_pedagogical_text(
        text=req.text,
        source_lang=req.source_lang,
        target_lang=req.target_lang,
        grade_level=req.grade_level,
        simplify_for_kids=req.simplify_for_kids,
    )

    log_id = log_translation(
        source_text=req.text,
        source_lang=req.source_lang,
        target_lang=req.target_lang,
        grade_level=req.grade_level,
        translated_text=result["translated_text"],
        transliteration=result.get("transliteration", ""),
        mode=result.get("mode", "offline_demo"),
    )

    return TranslateResponse(
        source_text=req.text,
        source_lang=req.source_lang,
        target_lang=req.target_lang,
        grade_level=req.grade_level,
        translated_text=result["translated_text"],
        transliteration=result.get("transliteration", ""),
        child_friendly_explanation=result.get("child_friendly_explanation", ""),
        pronunciation_tip=result.get("pronunciation_tip", ""),
        key_vocabulary=result.get("key_vocabulary", []),
        mode=result.get("mode", "offline_demo"),
        log_id=log_id,
    )


@app.websocket("/ws/translate")
async def websocket_live_translate(websocket: WebSocket) -> None:
    """Real-time classroom captioning and translation over WebSockets."""
    await websocket.accept()
    try:
        while True:
            payload = await websocket.receive_json()
            text = str(payload.get("text", "")).strip()
            if not text:
                await websocket.send_json({"error": "Empty text payload"})
                continue
            source_lang = str(payload.get("source_lang", "en"))
            target_lang = str(payload.get("target_lang", "kn"))
            grade_level = int(payload.get("grade_level", 3))
            simplify = bool(payload.get("simplify_for_kids", True))

            result = await translate_pedagogical_text(
                text=text,
                source_lang=source_lang,
                target_lang=target_lang,
                grade_level=grade_level,
                simplify_for_kids=simplify,
            )
            log_id = log_translation(
                source_text=text,
                source_lang=source_lang,
                target_lang=target_lang,
                grade_level=grade_level,
                translated_text=result["translated_text"],
                transliteration=result.get("transliteration", ""),
                mode=result.get("mode", "offline_demo"),
            )
            await websocket.send_json(
                {
                    "source_text": text,
                    "source_lang": source_lang,
                    "target_lang": target_lang,
                    "grade_level": grade_level,
                    "log_id": log_id,
                    **result,
                }
            )
    except WebSocketDisconnect:
        return


@app.post("/api/lessons/generate", response_model=LessonResponse)
async def create_lesson(req: LessonGenerateRequest) -> LessonResponse:
    if req.instruction_lang not in SUPPORTED_LANGUAGES or req.mother_tongue not in SUPPORTED_LANGUAGES:
        raise HTTPException(status_code=400, detail="Unsupported language code.")

    payload, mode = await generate_vernacular_lesson(
        topic=req.topic,
        subject=req.subject,
        grade_level=req.grade_level,
        instruction_lang=req.instruction_lang,
        mother_tongue=req.mother_tongue,
        include_quiz=req.include_quiz,
    )
    saved = save_lesson(
        topic=req.topic,
        subject=req.subject,
        grade_level=req.grade_level,
        instruction_lang=req.instruction_lang,
        mother_tongue=req.mother_tongue,
        payload=payload,
        mode=mode,
    )
    return LessonResponse(**saved)


@app.get("/api/lessons", response_model=List[LessonResponse])
async def get_lessons(limit: int = Query(default=25, ge=1, le=100)) -> List[LessonResponse]:
    return [LessonResponse(**item) for item in list_lessons(limit=limit)]


@app.get("/api/lessons/{lesson_id}", response_model=LessonResponse)
async def get_lesson(lesson_id: int) -> LessonResponse:
    item = get_lesson_by_id(lesson_id)
    if not item:
        raise HTTPException(status_code=404, detail="Lesson not found.")
    return LessonResponse(**item)


@app.delete("/api/lessons/{lesson_id}")
async def remove_lesson(lesson_id: int) -> Dict[str, Any]:
    deleted = delete_lesson_by_id(lesson_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Lesson not found.")
    return {"deleted": True, "lesson_id": lesson_id}


@app.post("/api/stories/generate", response_model=StoryResponse)
async def create_story(req: StoryGenerateRequest) -> StoryResponse:
    if req.mother_tongue not in SUPPORTED_LANGUAGES or req.bridge_lang not in SUPPORTED_LANGUAGES:
        raise HTTPException(status_code=400, detail="Unsupported language code.")

    payload, mode = await generate_bilingual_story(
        theme=req.theme,
        grade_level=req.grade_level,
        mother_tongue=req.mother_tongue,
        bridge_lang=req.bridge_lang,
        moral_focus=req.moral_focus,
    )
    saved = save_story(
        theme=req.theme,
        grade_level=req.grade_level,
        mother_tongue=req.mother_tongue,
        bridge_lang=req.bridge_lang,
        payload=payload,
        mode=mode,
    )
    return StoryResponse(**saved)


@app.get("/api/stories", response_model=List[StoryResponse])
async def get_stories(limit: int = Query(default=20, ge=1, le=50)) -> List[StoryResponse]:
    return [StoryResponse(**item) for item in list_stories(limit=limit)]


@app.get("/api/flashcards")
async def get_flashcards(
    mother_tongue: Optional[str] = Query(default="all"),
    category: Optional[str] = Query(default="all"),
) -> List[Dict[str, Any]]:
    return list_flashcards(mother_tongue=mother_tongue, category=category)


@app.post("/api/flashcards")
async def add_flashcard(req: FlashcardCreateRequest) -> Dict[str, Any]:
    if req.mother_tongue not in SUPPORTED_LANGUAGES:
        raise HTTPException(status_code=400, detail="Unsupported mother tongue.")
    payload = req.model_dump() if hasattr(req, "model_dump") else req.dict()
    return create_flashcard(payload)


@app.patch("/api/flashcards/{card_id}/mastery")
async def patch_flashcard_mastery(card_id: int, req: FlashcardMasteryUpdate) -> Dict[str, Any]:
    updated = update_flashcard_mastery(card_id, req.correct)
    if not updated:
        raise HTTPException(status_code=404, detail="Flashcard not found.")
    return updated


@app.post("/api/quiz/submit")
async def submit_quiz(req: QuizSubmitRequest) -> Dict[str, Any]:
    if req.score > req.total_questions:
        raise HTTPException(status_code=400, detail="Score cannot exceed total questions.")
    payload = req.model_dump() if hasattr(req, "model_dump") else req.dict()
    return record_quiz_attempt(payload)


@app.get("/api/analytics", response_model=AnalyticsResponse)
async def read_analytics() -> AnalyticsResponse:
    return AnalyticsResponse(**get_analytics())


# Serve static frontend assets & SPA entry point
if FRONTEND_DIR.exists():
    app.mount("/css", StaticFiles(directory=str(FRONTEND_DIR / "css")), name="css")
    app.mount("/js", StaticFiles(directory=str(FRONTEND_DIR / "js")), name="js")


@app.get("/")
async def serve_spa() -> FileResponse:
    index_path = FRONTEND_DIR / "index.html"
    if not index_path.exists():
        raise HTTPException(status_code=404, detail="Frontend index.html not found.")
    return FileResponse(str(index_path))
