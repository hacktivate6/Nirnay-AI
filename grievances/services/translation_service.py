import logging
import hashlib
from langdetect import detect, DetectorFactory
from deep_translator import GoogleTranslator
from django.core.cache import cache

DetectorFactory.seed = 0
logger = logging.getLogger(__name__)

SUPPORTED_LANGUAGES = {
    "en": "English",
    "hi": "Hindi (हिंदी)",
    "or": "Odia (ଓଡ଼ିଆ)",
    "bn": "Bengali (বাংলা)",
    "mr": "Marathi (मराठी)",
    "ta": "Tamil (தமிழ்)",
    "te": "Telugu (తెలుగు)",
    "kn": "Kannada (ಕನ್ನಡ)",
    "ml": "Malayalam (മലയാളം)",
    "gu": "Gujarati (ગુજરાતી)",
    "pa": "Punjabi (ਪੰਜਾਬੀ)",
    "es": "Spanish (Español)",
    "fr": "French (Français)",
    "de": "German (Deutsch)",
}

LANG_CODE_MAP = {
    "od": "or",
    "or-in": "or",
    "hi-in": "hi",
    "en-in": "en",
    "en-us": "en",
    "en-gb": "en",
    "bn-in": "bn",
    "mr-in": "mr",
    "ta-in": "ta",
    "te-in": "te",
    "kn-in": "kn",
    "ml-in": "ml",
    "gu-in": "gu",
    "pa-in": "pa",
}

_TRANSLATION_MEM_CACHE = {}


def normalize_lang_code(code: str) -> str:
    if not code:
        return "en"
    clean = str(code).strip().lower()
    return LANG_CODE_MAP.get(clean, clean.split("-")[0])


INDIC_SCRIPT_MAP = [
    (r"[\u0900-\u097F]", "hi"),  # Devanagari (Hindi, Marathi, Nepali)
    (r"[\u0980-\u09FF]", "bn"),  # Bengali / Assamese
    (r"[\u0B00-\u0B7F]", "or"),  # Odia
    (r"[\u0B80-\u0BFF]", "ta"),  # Tamil
    (r"[\u0C00-\u0C7F]", "te"),  # Telugu
    (r"[\u0C80-\u0CFF]", "kn"),  # Kannada
    (r"[\u0D00-\u0D7F]", "ml"),  # Malayalam
    (r"[\u0A00-\u0A7F]", "pa"),  # Punjabi (Gurmukhi)
    (r"[\u0A80-\u0AFF]", "gu"),  # Gujarati
]


def detect_language(text: str) -> str:
    """Detects the ISO language code of given text. Defaults to 'en' if uncertain or short."""
    if not text or len(text.strip()) < 3:
        return "en"

    # Direct script check for Indic languages to prevent false English detection
    import re
    for pattern, lang_code in INDIC_SCRIPT_MAP:
        if re.search(pattern, text):
            return lang_code

    try:
        lang = detect(text)
        return normalize_lang_code(lang)
    except Exception as e:
        logger.warning(f"Language detection fallback: {e}")
        return "en"


class TranslationService:
    @staticmethod
    def translate(text: str, target_language: str = "en", source_language: str = "auto") -> dict:
        """
        Reusable Translation Service.
        Translates text from source_language to target_language using server-side translation with caching.
        Returns:
        {
            "original_text": text,
            "source_language": source_lang_resolved,
            "translated_text": translated_str,
            "target_language": target_lang_clean,
            "is_translated": bool,
            "cached": bool
        }
        """
        if not text or not text.strip():
            return {
                "original_text": text,
                "source_language": source_language or "en",
                "translated_text": text,
                "target_language": target_language or "en",
                "is_translated": False,
                "cached": False
            }

        target_clean = normalize_lang_code(target_language)
        auto_det = detect_language(text)

        if not source_language or source_language == "auto" or (normalize_lang_code(source_language) == "en" and auto_det != "en"):
            source_clean = auto_det
        else:
            source_clean = normalize_lang_code(source_language)


        # If source and target are the same, return original text directly
        if source_clean == target_clean:
            return {
                "original_text": text,
                "source_language": source_clean,
                "translated_text": text,
                "target_language": target_clean,
                "is_translated": False,
                "cached": False
            }

        text_hash = hashlib.md5(text.strip().encode("utf-8")).hexdigest()
        cache_key = f"trans_{source_clean}_{target_clean}_{text_hash}"

        # 1. Check in-memory cache
        if cache_key in _TRANSLATION_MEM_CACHE:
            return {
                "original_text": text,
                "source_language": source_clean,
                "translated_text": _TRANSLATION_MEM_CACHE[cache_key],
                "target_language": target_clean,
                "is_translated": True,
                "cached": True
            }

        # 2. Check Django cache
        try:
            cached_val = cache.get(cache_key)
            if cached_val:
                _TRANSLATION_MEM_CACHE[cache_key] = cached_val
                return {
                    "original_text": text,
                    "source_language": source_clean,
                    "translated_text": cached_val,
                    "target_language": target_clean,
                    "is_translated": True,
                    "cached": True
                }
        except Exception:
            pass

        # 3. Call translation provider
        try:
            translator = GoogleTranslator(source=source_clean if source_clean != "auto" else "auto", target=target_clean)
            translated = translator.translate(text.strip())
            res_text = translated.strip() if translated else text.strip()

            _TRANSLATION_MEM_CACHE[cache_key] = res_text
            try:
                cache.set(cache_key, res_text, timeout=86400 * 7)
            except Exception:
                pass

            return {
                "original_text": text,
                "source_language": source_clean,
                "translated_text": res_text,
                "target_language": target_clean,
                "is_translated": True,
                "cached": False
            }
        except Exception as e:
            logger.warning(f"Translation error ({source_clean} -> {target_clean}): {e}")
            return {
                "original_text": text,
                "source_language": source_clean,
                "translated_text": text,
                "target_language": target_clean,
                "is_translated": False,
                "cached": False
            }


def normalize_and_translate_text(text: str, source_lang: str = None) -> dict:
    res = TranslationService.translate(text, target_language="en", source_language=source_lang or "auto")
    return {
        "original_text": res["original_text"],
        "detected_language": res["source_language"],
        "processed_text": res["translated_text"],
        "is_translated": res["is_translated"]
    }
