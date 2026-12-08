"""Unified AI provider layer supporting Google Gemini, OpenAI, and Offline fallback."""

from __future__ import annotations

import json
import re
from typing import Any, Dict, Optional

import httpx

from backend.config import (
    GEMINI_API_KEY,
    GEMINI_MODEL,
    OPENAI_API_KEY,
    OPENAI_MODEL,
    SUPPORTED_LANGUAGES,
    get_active_ai_mode,
)
from backend.services.vernacular_engine import (
    offline_generate_lesson,
    offline_generate_story,
    offline_translate,
)


def _extract_json_block(raw_text: str) -> Optional[Dict[str, Any]]:
    """Safely parse a JSON object from LLM text output (including fenced markdown)."""
    cleaned = raw_text.strip()
    fence_match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", cleaned, re.DOTALL)
    if fence_match:
        cleaned = fence_match.group(1)
    else:
        brace_match = re.search(r"(\{.*\})", cleaned, re.DOTALL)
        if brace_match:
            cleaned = brace_match.group(1)
    try:
        parsed = json.loads(cleaned)
        return parsed if isinstance(parsed, dict) else None
    except json.JSONDecodeError:
        return None


async def _call_gemini_json(system_prompt: str, user_prompt: str) -> Optional[Dict[str, Any]]:
    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"{GEMINI_MODEL}:generateContent?key={GEMINI_API_KEY}"
    )
    payload = {
        "system_instruction": {"parts": [{"text": system_prompt}]},
        "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
        "generationConfig": {
            "temperature": 0.4,
            "responseMimeType": "application/json",
        },
    }
    async with httpx.AsyncClient(timeout=25.0) as client:
        resp = await client.post(url, json=payload)
        resp.raise_for_status()
        data = resp.json()
    candidates = data.get("candidates", [])
    if not candidates:
        return None
    parts = candidates[0].get("content", {}).get("parts", [])
    if not parts:
        return None
    return _extract_json_block(parts[0].get("text", ""))


async def _call_openai_json(system_prompt: str, user_prompt: str) -> Optional[Dict[str, Any]]:
    url = "https://api.openai.com/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {OPENAI_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": OPENAI_MODEL,
        "temperature": 0.4,
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    }
    async with httpx.AsyncClient(timeout=25.0) as client:
        resp = await client.post(url, headers=headers, json=payload)
        resp.raise_for_status()
        data = resp.json()
    content = data["choices"][0]["message"]["content"]
    return _extract_json_block(content)


async def _invoke_llm_json(system_prompt: str, user_prompt: str) -> tuple[Optional[Dict[str, Any]], str]:
    mode = get_active_ai_mode()
    if mode == "offline_demo":
        return None, "offline_demo"
    try:
        if mode == "gemini":
            result = await _call_gemini_json(system_prompt, user_prompt)
            return result, "gemini" if result else "offline_demo"
        if mode == "openai":
            result = await _call_openai_json(system_prompt, user_prompt)
            return result, "openai" if result else "offline_demo"
    except Exception:
        return None, "offline_demo"
    return None, "offline_demo"


def _lang_label(code: str) -> str:
    meta = SUPPORTED_LANGUAGES.get(code, SUPPORTED_LANGUAGES["en"])
    return f"{meta['name']} ({meta['native_name']})"


async def translate_pedagogical_text(
    text: str,
    source_lang: str,
    target_lang: str,
    grade_level: int,
    simplify_for_kids: bool = True,
) -> Dict[str, Any]:
    """Translate and pedagogically adapt classroom speech/text for primary students."""
    system_prompt = (
        "You are BhashaVidya AI, an expert Mother-Tongue-Based Multilingual Education (MTB-MLE) "
        "primary-school teacher aligned with India's NEP 2020. Return ONLY valid JSON."
    )
    user_prompt = (
        f"Translate the following classroom text from {_lang_label(source_lang)} to {_lang_label(target_lang)} "
        f"for a Grade {grade_level} primary student. Simplify for kids: {simplify_for_kids}.\n"
        f"Input text: {text}\n\n"
        "Return JSON with exact keys:\n"
        '{"translated_text": "...", "transliteration": "...", "child_friendly_explanation": "...", '
        '"pronunciation_tip": "...", "key_vocabulary": [{"term": "...", "mother_tongue": "...", '
        '"transliteration": "...", "meaning": "...", "example": "..."}]}'
    )

    ai_result, mode = await _invoke_llm_json(system_prompt, user_prompt)
    if ai_result and ai_result.get("translated_text"):
        ai_result.setdefault("transliteration", "")
        ai_result.setdefault("child_friendly_explanation", "")
        ai_result.setdefault("pronunciation_tip", "")
        ai_result.setdefault("key_vocabulary", [])
        ai_result["mode"] = mode
        return ai_result

    return offline_translate(
        text=text,
        source_lang=source_lang,
        target_lang=target_lang,
        grade_level=grade_level,
        simplify_for_kids=simplify_for_kids,
    )


async def generate_vernacular_lesson(
    topic: str,
    subject: str,
    grade_level: int,
    instruction_lang: str,
    mother_tongue: str,
    include_quiz: bool = True,
) -> tuple[Dict[str, Any], str]:
    """Generate a full bilingual MTB-MLE lesson plan and formative quiz."""
    system_prompt = (
        "You are an expert primary-education curriculum designer specializing in Mother-Tongue-Based "
        "Multilingual Education (MTB-MLE) and NEP 2020 Foundational Literacy & Numeracy. Return ONLY valid JSON."
    )
    user_prompt = (
        f"Create a Grade {grade_level} {subject} lesson on '{topic}'. "
        f"Student mother tongue: {_lang_label(mother_tongue)}. Bridge/instruction language: {_lang_label(instruction_lang)}. "
        f"Include 4-question MCQ quiz: {include_quiz}.\n"
        "Return JSON with exact keys:\n"
        '{"title": "...", "bilingual_title": "...", "objectives": ["..."], '
        '"concept_explanation_mother_tongue": "...", "concept_explanation_bridge": "...", '
        '"local_analogy": "...", "classroom_activity": "...", "nep_2020_alignment": "...", '
        '"vocabulary_bridge": [{"term": "...", "mother_tongue": "...", "transliteration": "...", "meaning": "...", "example": "..."}], '
        '"quiz": [{"question": "...", "mother_tongue_question": "...", "options": ["A", "B", "C", "D"], "answer_index": 0, "explanation": "..."}]}'
    )

    ai_result, mode = await _invoke_llm_json(system_prompt, user_prompt)
    if ai_result and ai_result.get("title") and ai_result.get("vocabulary_bridge"):
        ai_result.setdefault("quiz", [])
        return ai_result, mode

    fallback = offline_generate_lesson(
        topic=topic,
        subject=subject,
        grade_level=grade_level,
        instruction_lang=instruction_lang,
        mother_tongue=mother_tongue,
        include_quiz=include_quiz,
    )
    return fallback, "offline_demo"


async def generate_bilingual_story(
    theme: str,
    grade_level: int,
    mother_tongue: str,
    bridge_lang: str,
    moral_focus: str,
) -> tuple[Dict[str, Any], str]:
    """Generate a culturally contextualized bilingual story for young readers."""
    system_prompt = (
        "You are a warm Indian children's storybook author creating bilingual reading passages "
        "for Grades 1-5 mother-tongue education. Return ONLY valid JSON."
    )
    user_prompt = (
        f"Write a short 3-paragraph bilingual story for Grade {grade_level} on the theme '{theme}' "
        f"with moral focus '{moral_focus}'. Mother tongue: {_lang_label(mother_tongue)}, "
        f"Bridge language: {_lang_label(bridge_lang)}.\n"
        "Return JSON with exact keys:\n"
        '{"title": "...", "bilingual_title": "...", '
        '"paragraphs": [{"mother_tongue_text": "...", "transliteration": "...", "bridge_text": "..."}], '
        '"vocabulary": [{"term": "...", "mother_tongue": "...", "transliteration": "...", "meaning": "...", "example": "..."}], '
        '"comprehension_questions": ["..."], "moral": "..."}'
    )

    ai_result, mode = await _invoke_llm_json(system_prompt, user_prompt)
    if ai_result and ai_result.get("title") and ai_result.get("paragraphs"):
        return ai_result, mode

    fallback = offline_generate_story(
        theme=theme,
        grade_level=grade_level,
        mother_tongue=mother_tongue,
        bridge_lang=bridge_lang,
        moral_focus=moral_focus,
    )
    return fallback, "offline_demo"
