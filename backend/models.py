"""Pydantic schemas for request validation and typed API responses."""

from __future__ import annotations

from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


class VocabularyItem(BaseModel):
    term: str
    mother_tongue: str
    transliteration: str = ""
    meaning: str = ""
    example: str = ""


class TranslateRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=2000)
    source_lang: str = Field(default="en", min_length=2, max_length=5)
    target_lang: str = Field(default="kn", min_length=2, max_length=5)
    grade_level: int = Field(default=3, ge=1, le=5)
    simplify_for_kids: bool = True


class TranslateResponse(BaseModel):
    source_text: str
    source_lang: str
    target_lang: str
    grade_level: int
    translated_text: str
    transliteration: str
    child_friendly_explanation: str
    pronunciation_tip: str
    key_vocabulary: List[VocabularyItem] = Field(default_factory=list)
    mode: str = "offline_demo"
    log_id: Optional[int] = None


class QuizQuestion(BaseModel):
    question: str
    mother_tongue_question: str = ""
    options: List[str]
    answer_index: int = Field(ge=0, le=3)
    explanation: str


class LessonGenerateRequest(BaseModel):
    topic: str = Field(..., min_length=2, max_length=200)
    subject: str = Field(default="Science")
    grade_level: int = Field(default=3, ge=1, le=5)
    instruction_lang: str = Field(default="en")
    mother_tongue: str = Field(default="kn")
    include_quiz: bool = True


class LessonResponse(BaseModel):
    id: int
    topic: str
    subject: str
    grade_level: int
    instruction_lang: str
    mother_tongue: str
    title: str
    bilingual_title: str
    objectives: List[str]
    concept_explanation_mother_tongue: str
    concept_explanation_bridge: str
    local_analogy: str
    classroom_activity: str
    nep_2020_alignment: str
    vocabulary_bridge: List[VocabularyItem]
    quiz: List[QuizQuestion]
    mode: str
    created_at: str


class StoryGenerateRequest(BaseModel):
    theme: str = Field(..., min_length=2, max_length=200)
    grade_level: int = Field(default=2, ge=1, le=5)
    mother_tongue: str = Field(default="kn")
    bridge_lang: str = Field(default="en")
    moral_focus: str = Field(default="Kindness and Curiosity")


class StoryParagraph(BaseModel):
    mother_tongue_text: str
    transliteration: str
    bridge_text: str


class StoryResponse(BaseModel):
    id: int
    title: str
    bilingual_title: str
    theme: str
    grade_level: int
    mother_tongue: str
    bridge_lang: str
    paragraphs: List[StoryParagraph]
    vocabulary: List[VocabularyItem]
    comprehension_questions: List[str]
    moral: str
    mode: str
    created_at: str


class FlashcardCreateRequest(BaseModel):
    category: str = Field(default="Science", max_length=60)
    grade_level: int = Field(default=2, ge=1, le=5)
    emoji: str = Field(default="📘", max_length=10)
    english_word: str = Field(..., min_length=1, max_length=100)
    mother_tongue: str = Field(default="kn")
    vernacular_word: str = Field(..., min_length=1, max_length=120)
    transliteration: str = Field(default="", max_length=120)
    example_sentence: str = Field(default="", max_length=300)


class FlashcardMasteryUpdate(BaseModel):
    correct: bool


class QuizSubmitRequest(BaseModel):
    student_name: str = Field(..., min_length=1, max_length=100)
    lesson_id: int
    score: int = Field(ge=0)
    total_questions: int = Field(ge=1)
    mother_tongue: str = Field(default="kn")
    grade_level: int = Field(default=3, ge=1, le=5)


class AnalyticsResponse(BaseModel):
    total_lessons: int
    total_translations: int
    total_stories: int
    total_flashcards: int
    mastered_flashcards: int
    quiz_attempts: int
    average_quiz_accuracy: float
    language_breakdown: List[Dict[str, Any]]
    recent_translations: List[Dict[str, Any]]
    recent_quiz_attempts: List[Dict[str, Any]]
