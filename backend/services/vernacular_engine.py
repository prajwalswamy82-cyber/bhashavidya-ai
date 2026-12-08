"""Offline Vernacular Pedagogy & Real-Time Translation Engine.

Provides immediate, authentic Mother-Tongue-Based Multilingual Education (MTB-MLE)
functionality for Grades 1-5 even when no external LLM API key is configured.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List

from backend.config import SUPPORTED_LANGUAGES

# Curated primary-education bilingual phrasebook across 8 languages
PHRASE_BOOK: Dict[str, Dict[str, Dict[str, str]]] = {
    "good morning children": {
        "kn": {"text": "ಶುಭೋದಯ ಮಕ್ಕಳೇ", "tr": "Śubhōdaya makkaḷē"},
        "hi": {"text": "सुप्रभात बच्चों", "tr": "Suprabhāt bacchoṁ"},
        "ta": {"text": "காலை வணக்கம் குழந்தைகளே", "tr": "Kālai vaṇakkam kuḻantaikaḷē"},
        "te": {"text": "శుభోదయం పిల్లలూ", "tr": "Śubhōdayam pillalū"},
        "mr": {"text": "शुभ प्रभात मुलांनो", "tr": "Śubha prabhāta mulānnō"},
        "bn": {"text": "সুপ্রভাত বাচ্চারা", "tr": "Suprabhāt bāccārā"},
        "ml": {"text": "സുപ്രഭാതം കുട്ടികളേ", "tr": "Suprabhātam kuṭṭikaḷē"},
        "en": {"text": "Good morning children", "tr": "Good morning children"},
    },
    "plants make their own food using sunlight": {
        "kn": {
            "text": "ಸಸ್ಯಗಳು ಸೂರ್ಯನ ಬೆಳಕನ್ನು ಬಳಸಿ ತಮ್ಮ ಆಹಾರವನ್ನು ತಾವೇ ತಯಾರಿಸುತ್ತವೆ.",
            "tr": "Sasyagaḷu sūryana beḷakannu baḷasi tamma āhāravannu tāvē tayārisuttave.",
        },
        "hi": {
            "text": "पौधे सूर्य के प्रकाश से अपना भोजन स्वयं बनाते हैं।",
            "tr": "Paudhe sūrya ke prakāś se apnā bhojan svayaṁ banāte haiṁ.",
        },
        "ta": {
            "text": "தாவரங்கள் சூரிய ஒளியைப் பயன்படுத்தி தங்கள் உணவைத் தாங்களே தயாரிக்கின்றன.",
            "tr": "Tāvaraṅkaḷ sūriya oḷiyaip payaṉpaṭutti taṅkaḷ uṇavait tāṅkaḷē tayārikkiṉṟaṉa.",
        },
        "te": {
            "text": "మొక్కలు సూర్యరశ్మిని ఉపయోగించి తమ ఆహారాన్ని తామే తయారు చేసుకుంటాయి.",
            "tr": "Mokkalu sūryaraśmini upayōgiñci tama āhārānni tāmē tayāru cēsukuṇṭāyi.",
        },
        "mr": {
            "text": "वनस्पती सूर्यप्रकाशाच्या मदतीने स्वतःचे अन्न तयार करतात.",
            "tr": "Vanaspatī sūryaprakāśācyā madatīnē svataḥcē anna tayāra karatāta.",
        },
        "bn": {
            "text": "গাছপালা সূর্যের আলো ব্যবহার করে নিজের খাবার নিজেই তৈরি করে।",
            "tr": "Gāchpālā sūryer ālo byabahār kare nijer khābār nijei tairi kare.",
        },
        "ml": {
            "text": "സസ്യങ്ങൾ സൂര്യപ്രകാശം ഉപയോഗിച്ച് സ്വന്തം ആഹാരം നിർമ്മിക്കുന്നു.",
            "tr": "Sasyaṅṅaḷ sūryaprakāśam upayōgiccu svantam āhāram nirmmikkunnu.",
        },
        "en": {
            "text": "Plants make their own food using sunlight.",
            "tr": "Plants make their own food using sunlight.",
        },
    },
    "water is essential for all living things": {
        "kn": {
            "text": "ಎಲ್ಲಾ ಜೀವಿಗಳಿಗೆ ನೀರು ಅತ್ಯಗತ್ಯವಾಗಿದೆ.",
            "tr": "Ellā jīvigaḷige nīru atyagatyavāgide.",
        },
        "hi": {
            "text": "सभी जीवित प्राणियों के लिए पानी बहुत आवश्यक है।",
            "tr": "Sabhī jīvit prāṇiyoṁ ke lie pānī bahut āvaśyak hai.",
        },
        "ta": {
            "text": "அனைத்து உயிரினங்களுக்கும் நீர் மிகவும் அவசியம்.",
            "tr": "Aṉaittu uyiriṉaṅkaḷukkum nīr mikavum avaciyam.",
        },
        "te": {
            "text": "అన్ని జీవులకు నీరు చాలా అవసరం.",
            "tr": "Anni jīvulaku nīru cālā avasaram.",
        },
        "mr": {
            "text": "सर्व सजीवांसाठी पाणी अत्यंत आवश्यक आहे.",
            "tr": "Sarva sajīvānsāṭhī pāṇī atyanta āvaśyaka āhē.",
        },
        "bn": {
            "text": "সব জীবের বেঁচে থাকার জন্য জল অত্যন্ত প্রয়োজনীয়।",
            "tr": "Sab jīber bē̃ce thākār janya jal atyanta prayōjanīya.",
        },
        "ml": {
            "text": "എല്ലാ ജീവജാലങ്ങൾക്കും വെള്ളം അത്യാവശ്യമാണ്.",
            "tr": "Ellā jīvajālaṅṅaḷkkum veḷḷam atyāvaśyamāṇa.",
        },
        "en": {
            "text": "Water is essential for all living things.",
            "tr": "Water is essential for all living things.",
        },
    },
    "the earth revolves around the sun": {
        "kn": {
            "text": "ಭೂಮಿಯು ಸೂರ್ಯನ ಸುತ್ತ ಸುತ್ತುತ್ತದೆ.",
            "tr": "Bhūmiyu sūryana sutta suttuttade.",
        },
        "hi": {
            "text": "पृथ्वी सूर्य के चारों ओर घूमती है।",
            "tr": "Pṛthvī sūrya ke cāroṁ or ghūmtī hai.",
        },
        "ta": {
            "text": "பூமி சூரியனைச் சுற்றி வருகிறது.",
            "tr": "Pūmi sūriyaṉaic cuṟṟi varukiṟatu.",
        },
        "te": {
            "text": "భూమి సూర్యుని చుట్టూ తిరుగుతుంది.",
            "tr": "Bhūmi sūryuni cuṭṭū tirugutundi.",
        },
        "mr": {
            "text": "पृथ्वी सूर्याभोवती फिरते.",
            "tr": "Pṛthvī sūryābhōvatī phiratē.",
        },
        "bn": {
            "text": "পৃথিবী সূর্যের চারপাশে ঘোরে।",
            "tr": "Pṛthibī sūryer cārapāśē ghōrē.",
        },
        "ml": {
            "text": "ഭൂമി സൂര്യന് ചുറ്റും കറങ്ങുന്നു.",
            "tr": "Bhūmi sūryanu cuṟṟum kaṟaṅṅunnu.",
        },
        "en": {
            "text": "The Earth revolves around the Sun.",
            "tr": "The Earth revolves around the Sun.",
        },
    },
}

# Core primary-school glossary for word-level mapping & vocabulary tables
GLOSSARY: Dict[str, Dict[str, Dict[str, str]]] = {
    "sun": {
        "kn": {"word": "ಸೂರ್ಯ", "tr": "Sūrya"},
        "hi": {"word": "सूर्य", "tr": "Sūrya"},
        "ta": {"word": "சூரியன்", "tr": "Sūriyaṉ"},
        "te": {"word": "సూర్యుడు", "tr": "Sūryuḍu"},
        "mr": {"word": "सूर्य", "tr": "Sūrya"},
        "bn": {"word": "সূর্য", "tr": "Sūrya"},
        "ml": {"word": "സൂര്യൻ", "tr": "Sūryan"},
        "en": {"word": "Sun", "tr": "Sun"},
    },
    "water": {
        "kn": {"word": "ನೀರು", "tr": "Nīru"},
        "hi": {"word": "पानी / जल", "tr": "Pānī / Jal"},
        "ta": {"word": "நீர்", "tr": "Nīr"},
        "te": {"word": "నీరు", "tr": "Nīru"},
        "mr": {"word": "पाणी", "tr": "Pāṇī"},
        "bn": {"word": "জল", "tr": "Jol"},
        "ml": {"word": "വെള്ളം", "tr": "Veḷḷam"},
        "en": {"word": "Water", "tr": "Water"},
    },
    "plant": {
        "kn": {"word": "ಸಸ್ಯ", "tr": "Sasya"},
        "hi": {"word": "पौधा", "tr": "Paudhā"},
        "ta": {"word": "தாவரம்", "tr": "Tāvaram"},
        "te": {"word": "మొక్క", "tr": "Mokka"},
        "mr": {"word": "रोप / वनस्पती", "tr": "Rōpa / Vanaspatī"},
        "bn": {"word": "গাছ", "tr": "Gāch"},
        "ml": {"word": "ചെടി / സസ്യം", "tr": "Ceṭi / Sasyam"},
        "en": {"word": "Plant", "tr": "Plant"},
    },
    "sunlight": {
        "kn": {"word": "ಸೂರ್ಯನ ಬೆಳಕು", "tr": "Sūryana beḷaku"},
        "hi": {"word": "सूर्य का प्रकाश", "tr": "Sūrya kā prakāś"},
        "ta": {"word": "சூரிய ஒளி", "tr": "Sūriya oḷi"},
        "te": {"word": "సూర్యరశ్మి", "tr": "Sūryaraśmi"},
        "mr": {"word": "सूर्यप्रकाश", "tr": "Sūryaprakāśa"},
        "bn": {"word": "সূর্যের আলো", "tr": "Sūryer ālo"},
        "ml": {"word": "സൂര്യപ്രകാശം", "tr": "Sūryaprakāśam"},
        "en": {"word": "Sunlight", "tr": "Sunlight"},
    },
    "food": {
        "kn": {"word": "ಆಹಾರ", "tr": "Āhāra"},
        "hi": {"word": "भोजन", "tr": "Bhojan"},
        "ta": {"word": "உணவு", "tr": "Uṇavu"},
        "te": {"word": "ఆహారం", "tr": "Āhāram"},
        "mr": {"word": "अन्न", "tr": "Anna"},
        "bn": {"word": "খাবার", "tr": "Khābār"},
        "ml": {"word": "ആഹാരം", "tr": "Āhāram"},
        "en": {"word": "Food", "tr": "Food"},
    },
    "earth": {
        "kn": {"word": "ಭೂಮಿ", "tr": "Bhūmi"},
        "hi": {"word": "पृथ्वी", "tr": "Pṛthvī"},
        "ta": {"word": "பூமி", "tr": "Pūmi"},
        "te": {"word": "భూమి", "tr": "Bhūmi"},
        "mr": {"word": "पृथ्वी", "tr": "Pṛthvī"},
        "bn": {"word": "পৃথিবী", "tr": "Pṛthibī"},
        "ml": {"word": "ഭൂമി", "tr": "Bhūmi"},
        "en": {"word": "Earth", "tr": "Earth"},
    },
    "rain": {
        "kn": {"word": "ಮಳೆ", "tr": "Maḷe"},
        "hi": {"word": "बारिश / वर्षा", "tr": "Bāriś / Varṣā"},
        "ta": {"word": "மழை", "tr": "Maḻai"},
        "te": {"word": "వర్షం", "tr": "Varṣam"},
        "mr": {"word": "पाऊस", "tr": "Pāūsa"},
        "bn": {"word": "বৃষ্টি", "tr": "Bṛṣṭi"},
        "ml": {"word": "മഴ", "tr": "Maḻa"},
        "en": {"word": "Rain", "tr": "Rain"},
    },
    "cloud": {
        "kn": {"word": "ಮೋಡ", "tr": "Mōḍa"},
        "hi": {"word": "बादल", "tr": "Bādal"},
        "ta": {"word": "மேகம்", "tr": "Mēkam"},
        "te": {"word": "మేఘం", "tr": "Mēgham"},
        "mr": {"word": "ढग", "tr": "Ḍhaga"},
        "bn": {"word": "মেঘ", "tr": "Mēgh"},
        "ml": {"word": "മേഘം", "tr": "Mēgham"},
        "en": {"word": "Cloud", "tr": "Cloud"},
    },
    "fraction": {
        "kn": {"word": "ಭಿನ್ನರಾಶಿ", "tr": "Bhinnarāśi"},
        "hi": {"word": "भिन्न", "tr": "Bhinn"},
        "ta": {"word": "பின்னம்", "tr": "Piṉṉam"},
        "te": {"word": "భిన్నం", "tr": "Bhinnam"},
        "mr": {"word": "अपूर्णांक", "tr": "Apūrṇāṅka"},
        "bn": {"word": "ভগ্নাংশ", "tr": "Bhagnāṁśa"},
        "ml": {"word": "ഭിന്നസംഖ്യ", "tr": "Bhinnasaṅkhya"},
        "en": {"word": "Fraction", "tr": "Fraction"},
    },
    "leaf": {
        "kn": {"word": "ಎಲೆ", "tr": "Ele"},
        "hi": {"word": "पत्ता", "tr": "Pattā"},
        "ta": {"word": "இலை", "tr": "Ilai"},
        "te": {"word": "ఆకు", "tr": "Āku"},
        "mr": {"word": "पान", "tr": "Pāna"},
        "bn": {"word": "পাতা", "tr": "Pātā"},
        "ml": {"word": "ഇല", "tr": "Ila"},
        "en": {"word": "Leaf", "tr": "Leaf"},
    },
    "root": {
        "kn": {"word": "ಬೇರು", "tr": "Bēru"},
        "hi": {"word": "जड़", "tr": "Jaḍ"},
        "ta": {"word": "வேர்", "tr": "Vēr"},
        "te": {"word": "వేరు", "tr": "Vēru"},
        "mr": {"word": "मूळ", "tr": "Mūḷa"},
        "bn": {"word": "শিকড়", "tr": "Śikaḍ"},
        "ml": {"word": "വേര്", "tr": "Vēra"},
        "en": {"word": "Root", "tr": "Root"},
    },
    "tree": {
        "kn": {"word": "ಮರ", "tr": "Mara"},
        "hi": {"word": "पेड़", "tr": "Peḍ"},
        "ta": {"word": "மரம்", "tr": "Maram"},
        "te": {"word": "చెట్టు", "tr": "Ceṭṭu"},
        "mr": {"word": "झाड", "tr": "Jhāḍ"},
        "bn": {"word": "গাছ", "tr": "Gāch"},
        "ml": {"word": "മരം", "tr": "Maram"},
        "en": {"word": "Tree", "tr": "Tree"},
    },
    "number": {
        "kn": {"word": "ಸಂಖ್ಯೆ", "tr": "Saṅkhye"},
        "hi": {"word": "संख्या", "tr": "Saṅkhyā"},
        "ta": {"word": "எண்", "tr": "Eṇ"},
        "te": {"word": "సంఖ్య", "tr": "Saṅkhya"},
        "mr": {"word": "संख्या", "tr": "Saṅkhyā"},
        "bn": {"word": "সংখ্যা", "tr": "Saṅkhyā"},
        "ml": {"word": "സംഖ്യ", "tr": "Saṅkhya"},
        "en": {"word": "Number", "tr": "Number"},
    },
    "air": {
        "kn": {"word": "ಗಾಳಿ", "tr": "Gāḷi"},
        "hi": {"word": "हवा / वायु", "tr": "Havā / Vāyu"},
        "ta": {"word": "காற்று", "tr": "Kāṟṟu"},
        "te": {"word": "గాలి", "tr": "Gāli"},
        "mr": {"word": "हवा", "tr": "Havā"},
        "bn": {"word": "বাতাস", "tr": "Bātās"},
        "ml": {"word": "വായു / കാറ്റ്", "tr": "Vāyu / Kāṟṟa"},
        "en": {"word": "Air", "tr": "Air"},
    },
}


def _lang_name(code: str) -> str:
    return SUPPORTED_LANGUAGES.get(code, SUPPORTED_LANGUAGES["en"])["name"]


def _lang_native(code: str) -> str:
    return SUPPORTED_LANGUAGES.get(code, SUPPORTED_LANGUAGES["en"])["native_name"]


def _extract_vocab(text: str, target_lang: str) -> List[Dict[str, str]]:
    tokens = set(re.findall(r"[a-zA-Z]+", text.lower()))
    items: List[Dict[str, str]] = []
    for key, lang_map in GLOSSARY.items():
        if key in tokens or f"{key}s" in tokens:
            entry = lang_map.get(target_lang, lang_map["en"])
            items.append(
                {
                    "term": key.capitalize(),
                    "mother_tongue": entry["word"],
                    "transliteration": entry["tr"],
                    "meaning": f"Primary concept term for '{key}'",
                    "example": f"We learn about {key} ({entry['word']}) in class today.",
                }
            )
    if not items:
        fallback_keys = ["water", "sun", "plant"]
        for key in fallback_keys[:2]:
            entry = GLOSSARY[key].get(target_lang, GLOSSARY[key]["en"])
            items.append(
                {
                    "term": key.capitalize(),
                    "mother_tongue": entry["word"],
                    "transliteration": entry["tr"],
                    "meaning": f"Core Grade-level vocabulary: {key}",
                    "example": f"Look at the {key} ({entry['word']}) around us.",
                }
            )
    return items[:5]


def offline_translate(
    text: str,
    source_lang: str,
    target_lang: str,
    grade_level: int,
    simplify_for_kids: bool = True,
) -> Dict[str, Any]:
    """Translate text using curated primary-grade phrasebook + glossary enrichment."""
    normalized = re.sub(r"[^\w\s]", "", text.strip().lower())
    normalized = re.sub(r"\s+", " ", normalized)

    vocab = _extract_vocab(text, target_lang)
    target_meta = SUPPORTED_LANGUAGES.get(target_lang, SUPPORTED_LANGUAGES["kn"])

    if normalized in PHRASE_BOOK and target_lang in PHRASE_BOOK[normalized]:
        match = PHRASE_BOOK[normalized][target_lang]
        translated_text = match["text"]
        transliteration = match["tr"]
    else:
        # Build glossary-assisted classroom translation when running in offline demo mode
        replaced_words = []
        tr_words = []
        for raw_word in text.strip().split():
            clean = re.sub(r"[^\w]", "", raw_word.lower())
            singular = clean[:-1] if clean.endswith("s") and clean[:-1] in GLOSSARY else clean
            if singular in GLOSSARY and target_lang in GLOSSARY[singular]:
                g = GLOSSARY[singular][target_lang]
                replaced_words.append(f"{g['word']}")
                tr_words.append(g["tr"])
            else:
                replaced_words.append(raw_word)
                tr_words.append(raw_word)
        translated_text = (
            f"[{target_meta['native_name']}] " + " ".join(replaced_words)
            if target_lang != "en"
            else text.strip()
        )
        transliteration = " ".join(tr_words)

    if simplify_for_kids:
        explanation = (
            f"Grade {grade_level} Child-Friendly Explanation ({target_meta['name']} / {target_meta['native_name']}): "
            f"Break this idea into small steps using everyday classroom objects. "
            f"First read the mother-tongue sentence aloud slowly, then connect each key word back to the {_lang_name(source_lang)} term."
        )
    else:
        explanation = (
            f"Direct classroom translation from {_lang_name(source_lang)} to {target_meta['name']} "
            f"adapted for Grade {grade_level} learners."
        )

    return {
        "translated_text": translated_text,
        "transliteration": transliteration,
        "child_friendly_explanation": explanation,
        "pronunciation_tip": (
            f"Speak each syllable clearly in {target_meta['name']} ({target_meta['native_name']}), "
            f"pause after key nouns, and let students repeat in chorus."
        ),
        "key_vocabulary": vocab,
        "mode": "offline_demo",
    }


def offline_generate_lesson(
    topic: str,
    subject: str,
    grade_level: int,
    instruction_lang: str,
    mother_tongue: str,
    include_quiz: bool = True,
) -> Dict[str, Any]:
    """Generate a complete NEP 2020 MTB-MLE primary lesson plan in offline mode."""
    mt_name = _lang_name(mother_tongue)
    mt_native = _lang_native(mother_tongue)
    inst_name = _lang_name(instruction_lang)

    topic_lower = topic.lower()

    if "photo" in topic_lower or "plant" in topic_lower:
        vocab_keys = ["plant", "sunlight", "leaf", "water", "root", "food"]
        local_analogy = (
            "Think of a green leaf like a tiny kitchen in our home! Just as we need water, ingredients, "
            "and stove heat to cook a meal, a plant's leaf uses water from the roots, air, and warm sunlight "
            "to cook its own food."
        )
        activity = (
            "Leaf Rubbing & Sunlight Hunt: Place two potted saplings—one near a sunny window and one in a dark cupboard—"
            "for 3 days. Ask students to draw both in their notebook and label Leaf, Root, Water, and Sun in both "
            f"{mt_name} ({mt_native}) and {inst_name}."
        )
    elif "water" in topic_lower or "rain" in topic_lower:
        vocab_keys = ["water", "sun", "cloud", "rain", "air", "earth"]
        local_analogy = (
            "Remember watching steam rise from a warm pot of rice or tea and form droplets on the lid? "
            "The Sun heats pond and river water the same way, turning it into clouds that return to our village as cool rain."
        )
        activity = (
            "Water Cycle in a Jar: Pour warm water into a clear glass jar, cover it with a cool plate, "
            "and watch tiny rain droplets form. Students narrate the steps aloud in "
            f"{mt_name} ({mt_native}) before writing the {inst_name} labels."
        )
    elif "fraction" in topic_lower or "math" in topic_lower or "number" in topic_lower:
        vocab_keys = ["fraction", "number", "food", "water"]
        local_analogy = (
            "Imagine sharing one round chapati, dosa, or mango equally among 4 friends. "
            "Each equal piece is one-fourth (1/4). When all 4 equal pieces come back together, they make 1 whole!"
        )
        activity = (
            "Paper-Folding Chapati Fractions: Give each child a circular paper cutout. Fold it in half (1/2), "
            "then in quarters (1/4). Color one section and say the fraction name aloud in "
            f"{mt_name} ({mt_native}) and {inst_name}."
        )
    else:
        vocab_keys = ["earth", "sun", "water", "tree", "air"]
        local_analogy = (
            f"Connect '{topic}' to what children see on their walk to school—local trees, markets, weather, "
            f"and family routines—so they grasp the concept intuitively in {mt_name} before memorizing {inst_name} terms."
        )
        activity = (
            f"Think-Pair-Share in Mother Tongue: Ask pairs of Grade {grade_level} students to draw one picture "
            f"showing '{topic}' in their daily life and explain it in {mt_name} ({mt_native}) to the class."
        )

    vocab_bridge: List[Dict[str, str]] = []
    for key in vocab_keys:
        entry = GLOSSARY[key].get(mother_tongue, GLOSSARY[key]["en"])
        vocab_bridge.append(
            {
                "term": key.capitalize(),
                "mother_tongue": entry["word"],
                "transliteration": entry["tr"],
                "meaning": f"Essential {subject} word for Grade {grade_level}",
                "example": f"In '{topic}', we observe {key} ({entry['word']}).",
            }
        )

    mt_greeting = PHRASE_BOOK["good morning children"].get(mother_tongue, PHRASE_BOOK["good morning children"]["en"])["text"]
    mt_sample = PHRASE_BOOK["plants make their own food using sunlight"].get(mother_tongue, {}).get("text", "")

    concept_mt = (
        f"{mt_greeting}! Today we explore '{topic}' in {mt_name} ({mt_native}). "
        f"Key mother-tongue anchors: "
        + ", ".join(f"{v['mother_tongue']} ({v['transliteration']} = {v['term']})" for v in vocab_bridge[:4])
        + ". "
        + (f"Example sentence: {mt_sample}" if ("plant" in topic_lower or "photo" in topic_lower) and mt_sample else
           f"Encourage children to ask 'Why?' and 'How?' in {mt_name} first so conceptual clarity comes naturally.")
    )

    concept_bridge = (
        f"Bridge to {inst_name} (Grade {grade_level} {subject}): Once learners explain '{topic}' comfortably "
        f"in {mt_name}, map each familiar idea to its {inst_name} term using the Vocabulary Bridge table. "
        f"Keep sentences under 10 words and pair every new term with a gesture or blackboard sketch."
    )

    quiz: List[Dict[str, Any]] = []
    if include_quiz:
        first_v = vocab_bridge[0]
        second_v = vocab_bridge[1] if len(vocab_bridge) > 1 else vocab_bridge[0]
        quiz = [
            {
                "question": f"What is the {mt_name} word for '{first_v['term']}'?",
                "mother_tongue_question": f"'{first_v['term']}' ({mt_native}) = ?",
                "options": [
                    f"{first_v['mother_tongue']} ({first_v['transliteration']})",
                    f"{second_v['mother_tongue']} ({second_v['transliteration']})",
                    "Book / Pustaka",
                    "None of these",
                ],
                "answer_index": 0,
                "explanation": f"'{first_v['term']}' translates to {first_v['mother_tongue']} ({first_v['transliteration']}) in {mt_name}.",
            },
            {
                "question": f"Why do we start learning '{topic}' in our mother tongue ({mt_name}) first?",
                "mother_tongue_question": f"Why use {mt_native} first in class?",
                "options": [
                    "To understand the core idea deeply and joyfully",
                    "To skip drawing pictures",
                    "To avoid asking questions",
                    "Only for older college students",
                ],
                "answer_index": 0,
                "explanation": "Research and NEP 2020 show children build stronger conceptual foundations when learning in their home language first.",
            },
            {
                "question": f"Which classroom activity best reinforces '{topic}' for Grade {grade_level}?",
                "mother_tongue_question": f"Best hands-on activity for '{topic}'?",
                "options": [
                    "Memorizing a long textbook page silently",
                    "Hands-on observation, drawing, and bilingual labeling",
                    "Copying words 50 times without meaning",
                    "Skipping vocabulary practice",
                ],
                "answer_index": 1,
                "explanation": "Hands-on observation paired with bilingual labeling connects concrete experience to both mother tongue and bridge language.",
            },
            {
                "question": f"Which of these is a key term we learned in '{topic}'?",
                "mother_tongue_question": f"Key term in '{topic}'?",
                "options": [
                    f"{second_v['term']} ({second_v['mother_tongue']})",
                    "Submarine engine",
                    "Quantum gravity",
                    "Stock exchange",
                ],
                "answer_index": 0,
                "explanation": f"{second_v['term']} ({second_v['mother_tongue']}) is directly part of our Grade {grade_level} lesson on {topic}.",
            },
        ]

    return {
        "title": f"Grade {grade_level} {subject}: {topic}",
        "bilingual_title": f"{topic} — {mt_native} ({mt_name}) & {inst_name} Bridge Lesson",
        "objectives": [
            f"Understand the core idea of '{topic}' clearly in {mt_name} ({mt_native}).",
            f"Recognize and pronounce {len(vocab_bridge)} key bilingual vocabulary terms across {mt_name} and {inst_name}.",
            f"Apply '{topic}' to an everyday local example through a hands-on Grade {grade_level} activity.",
        ],
        "concept_explanation_mother_tongue": concept_mt,
        "concept_explanation_bridge": concept_bridge,
        "local_analogy": local_analogy,
        "classroom_activity": activity,
        "nep_2020_alignment": (
            f"Aligned with NEP 2020 Para 4.11 (Mother-Tongue / Home Language Medium up to Grade 5) & "
            f"FLN (Foundational Literacy and Numeracy) bilingual scaffolding for Grade {grade_level}."
        ),
        "vocabulary_bridge": vocab_bridge,
        "quiz": quiz,
    }


def offline_generate_story(
    theme: str,
    grade_level: int,
    mother_tongue: str,
    bridge_lang: str,
    moral_focus: str,
) -> Dict[str, Any]:
    """Generate a culturally grounded bilingual primary-grade story in offline mode."""
    mt_name = _lang_name(mother_tongue)
    mt_native = _lang_native(mother_tongue)
    sun = GLOSSARY["sun"].get(mother_tongue, GLOSSARY["sun"]["en"])
    water = GLOSSARY["water"].get(mother_tongue, GLOSSARY["water"]["en"])
    plant = GLOSSARY["plant"].get(mother_tongue, GLOSSARY["plant"]["en"])
    rain = GLOSSARY["rain"].get(mother_tongue, GLOSSARY["rain"]["en"])

    story_samples = {
        "kn": [
            (
                f"ಒಂದು ಪುಟ್ಟ ಹಳ್ಳಿಯಲ್ಲಿ ಅನನ್ಯಾ ಎಂಬ ಹುಡುಗಿ ವಾಸಿಸುತ್ತಿದ್ದಳು. ಪ್ರತಿದಿನ ಬೆಳಿಗ್ಗೆ {sun['word']} ಉದಯಿಸಿದಾಗ ಅವಳು ತನ್ನ ತೋಟದ {plant['word']}ಗಳಿಗೆ {water['word']} ಹಾಕುತ್ತಿದ್ದಳು.",
                f"Ondu puṭṭa haḷḷiyalli Ananyā emba huḍugi vāsisuttiddaḷu. Pratidina beḷigge {sun['tr']} udayisidāga avaḷu tanna tōṭada {plant['tr']}gaḷige {water['tr']} hākuttiddaḷu.",
                f"In a small village lived a curious girl named Ananya. Every morning when the Sun rose, she watered the plants in her little garden while exploring '{theme}'.",
            ),
            (
                f"ಒಂದು ದಿನ ಜೋರಾಗಿ {rain['word']} ಬಂತು. ಚಿಕ್ಕ ಸಸಿಗಳು ನಗುತ್ತಾ ಹೊಸ ಎಲೆಗಳನ್ನು ಬಿಟ್ಟವು. ಪ್ರಕೃತಿಯನ್ನು ಪ್ರೀತಿಸಿದರೆ ಅದು ನಮಗೆಲ್ಲರಿಗೂ ಸಂತೋಷ ನೀಡುತ್ತದೆ ಎಂದು ಅವಳು ಅರಿತಳು.",
                f"Ondu dina jōrāgi {rain['tr']} bantu. Cikka sasigaḷu naguttā hosa elegaḷannu biṭṭavu. Prakṛtiyannu prītisidare adu namagellarigū santōṣa nīḍuttade endu avaḷu aritaḷu.",
                f"One day, gentle rain arrived. The tiny saplings smiled and grew fresh green leaves. Ananya realized that caring for nature and practicing {moral_focus.lower()} brings joy to everyone.",
            ),
        ],
        "hi": [
            (
                f"एक छोटे से गाँव में अनन्या नाम की बच्ची रहती थी। हर सुबह जब {sun['word']} निकलता, वह अपने बगीचे के {plant['word']} को {water['word']} देती थी।",
                f"Ek chhoṭe se gāṁv meṁ Ananyā nām kī baccī rahtī thī. Har subah jab {sun['tr']} nikaltā, vah apne bagīce ke {plant['tr']} ko {water['tr']} detī thī.",
                f"In a small village lived a curious girl named Ananya. Every morning when the Sun rose, she watered the plants in her garden while learning about '{theme}'.",
            ),
            (
                f"एक दिन ठंडी {rain['word']} आई और सारे पौधे खिल उठे। अनन्या ने सीखा कि मिल-जुलकर रहने और जिज्ञासु बनने से दुनिया और सुंदर बनती है।",
                f"Ek din ṭhaṇḍī {rain['tr']} āī aur sāre paudhe khil uṭhe. Ananyā ne sīkhā ki mil-julkar rahne aur jijñāsu banne se duniyā aur sundar bantī hai.",
                f"One day, cool rain arrived and all the plants blossomed. Ananya learned that {moral_focus.lower()} makes the world brighter for everyone.",
            ),
        ],
    }

    if mother_tongue in story_samples:
        paragraphs = [
            {
                "mother_tongue_text": p[0],
                "transliteration": p[1],
                "bridge_text": p[2],
            }
            for p in story_samples[mother_tongue]
        ]
    else:
        paragraphs = [
            {
                "mother_tongue_text": f"[{mt_native}] {sun['word']} • {plant['word']} • {water['word']} — Every morning, little Ananya observed {theme} in her village garden with wonder.",
                "transliteration": f"{sun['tr']} • {plant['tr']} • {water['tr']} — Ananya observed {theme} in her garden.",
                "bridge_text": f"In a sunny village, Grade {grade_level} student Ananya loved observing {theme}. She noticed how {sun['word']} (Sun) and {water['word']} (Water) helped every {plant['word']} (Plant) grow.",
            },
            {
                "mother_tongue_text": f"[{mt_native}] When gentle {rain['word']} fell, Ananya shared what she discovered with her classmates, celebrating {moral_focus}.",
                "transliteration": f"Gentle {rain['tr']} fell and Ananya shared her discovery.",
                "bridge_text": f"When the gentle rain arrived, Ananya shared her notebook drawings with her friends, showing how {moral_focus.lower()} helps the whole community thrive.",
            },
        ]

    vocab = [
        {
            "term": key.capitalize(),
            "mother_tongue": GLOSSARY[key].get(mother_tongue, GLOSSARY[key]["en"])["word"],
            "transliteration": GLOSSARY[key].get(mother_tongue, GLOSSARY[key]["en"])["tr"],
            "meaning": f"Story keyword in {mt_name}",
            "example": f"Used in Ananya's story about {theme}.",
        }
        for key in ["sun", "water", "plant", "rain"]
    ]

    return {
        "title": f"Ananya and the Wonder of {theme}",
        "bilingual_title": f"Ananya & {theme} ({mt_native} – {_lang_name(bridge_lang)} Bilingual Story)",
        "paragraphs": paragraphs,
        "vocabulary": vocab,
        "comprehension_questions": [
            f"What did Ananya do every morning when the {sun['word']} (Sun) rose?",
            f"How did {rain['word']} (Rain) help the {plant['word']} (Plants)?",
            f"How can you practice '{moral_focus}' at home or in school today?",
        ],
        "moral": f"{moral_focus}: Observing the world in our mother tongue makes learning joyful and lasting.",
    }
