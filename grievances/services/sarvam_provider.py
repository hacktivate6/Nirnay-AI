import os
import logging
import time
import requests
from django.conf import settings

logger = logging.getLogger(__name__)

# BCP-47 language code mapping for Sarvam AI Saaras v3 model
SARVAM_LANGUAGE_MAPPING = {
    "en": "en-IN",
    "hi": "hi-IN",
    "bn": "bn-IN",
    "or": "or-IN",
    "od": "or-IN",
    "mr": "mr-IN",
    "ta": "ta-IN",
    "te": "te-IN",
    "kn": "kn-IN",
    "ml": "ml-IN",
    "gu": "gu-IN",
    "pa": "pa-IN",
    "es": "es-ES",
    "fr": "fr-FR",
    "de": "de-DE",
    "auto": "unknown",
}


class SarvamSpeechProvider:
    """
    Modular Speech Provider for Sarvam AI Multilingual Speech-to-Text API (Saaras v3 model).
    Communicates securely via server-side Django backend environment credentials.
    """

    def __init__(self, api_key=None, model=None, endpoint=None):
        self.api_key = (
            api_key if api_key is not None
            else (os.environ.get("SARVAM_API_KEY") or getattr(settings, "SARVAM_API_KEY", None))
        )
        self.model = (
            model if model is not None
            else (os.environ.get("SARVAM_STT_MODEL") or getattr(settings, "SARVAM_STT_MODEL", "saaras:v3"))
        )
        self.endpoint = (
            endpoint if endpoint is not None
            else (os.environ.get("SARVAM_STT_ENDPOINT") or getattr(settings, "SARVAM_STT_ENDPOINT", "https://api.sarvam.ai/speech-to-text"))
        )

    def transcribe(self, audio_file_path, language="auto", mode="transcribe"):
        """
        Transcribes an audio file into text using Sarvam AI Speech-to-Text API (Saaras v3).

        :param audio_file_path: Absolute path to local audio file (.wav, .webm, .mp3, etc.)
        :param language: Language code ('en', 'hi', 'bn', 'or', 'mr', 'ta', 'te', 'kn', 'ml', 'gu', 'pa', 'auto')
        :param mode: Output mode ('transcribe', 'translate', 'verbatim', 'translit', 'codemix')
        :return: dict with keys 'success', 'transcript' or 'error', 'language', 'provider'
        """
        start_time = time.time()

        # Step 1: Validate API key configuration
        if not self.api_key or not str(self.api_key).strip():
            logger.warning("[SarvamSpeechProvider] SARVAM_API_KEY environment variable is not configured.")
            return {
                "success": False,
                "error": "Voice transcription is not configured. Please try again or enter your complaint using text."
            }

        # Step 2: Validate audio file existence
        if not audio_file_path or not os.path.exists(audio_file_path):
            logger.error(f"[SarvamSpeechProvider] Audio file not found at path: {audio_file_path}")
            return {
                "success": False,
                "error": "Voice transcription could not be completed. Please try again or enter your complaint using text."
            }

        audio_size = os.path.getsize(audio_file_path)
        if audio_size == 0:
            logger.warning(f"[SarvamSpeechProvider] Empty audio file uploaded: {audio_file_path}")
            return {
                "success": False,
                "error": "Voice transcription could not be completed. Please try again or enter your complaint using text."
            }

        # Step 3: Resolve BCP-47 language code mapping
        lang_key = (language or "auto").strip().lower().split("-")[0]
        sarvam_lang = SARVAM_LANGUAGE_MAPPING.get(lang_key, "unknown")

        filename = os.path.basename(audio_file_path)
        ext = os.path.splitext(filename)[1].lower()

        logger.info(
            f"[SarvamSpeechProvider] Processing transcription request: file='{filename}', "
            f"size={audio_size} bytes, requested_lang='{language}', sarvam_lang='{sarvam_lang}', "
            f"model='{self.model}', mode='{mode}'"
        )

        headers = {
            "api-subscription-key": self.api_key.strip()
        }

        form_data = {
            "model": self.model,
            "mode": mode,
        }

        if sarvam_lang and sarvam_lang != "unknown":
            form_data["language_code"] = sarvam_lang
        else:
            form_data["language_code"] = "unknown"

        try:
            with open(audio_file_path, "rb") as audio_file:
                files = {
                    "file": (filename, audio_file, f"audio/{ext.lstrip('.') or 'wav'}")
                }

                response = requests.post(
                    self.endpoint,
                    headers=headers,
                    data=form_data,
                    files=files,
                    timeout=30
                )

            elapsed = round(time.time() - start_time, 2)

            if response.status_code == 200:
                try:
                    res_data = response.json()
                except Exception as parse_err:
                    logger.error(
                        f"[SarvamSpeechProvider] Failed to parse JSON response: {parse_err}. "
                        f"Response text preview: {response.text[:200]}"
                    )
                    return {
                        "success": False,
                        "error": "Voice transcription could not be completed. Please try again or enter your complaint using text."
                    }

                transcript_text = None
                detected_lang = sarvam_lang

                if isinstance(res_data, dict):
                    transcript_text = (
                        res_data.get("transcript")
                        or res_data.get("text")
                        or res_data.get("transcript_text")
                    )
                    if "language_code" in res_data:
                        detected_lang = res_data.get("language_code")
                elif isinstance(res_data, str):
                    transcript_text = res_data

                if transcript_text and str(transcript_text).strip():
                    cleaned_transcript = str(transcript_text).strip()
                    logger.info(
                        f"[SarvamSpeechProvider] Transcription successful: length={len(cleaned_transcript)} chars, "
                        f"detected_lang='{detected_lang}', duration={elapsed}s"
                    )
                    return {
                        "success": True,
                        "transcript": cleaned_transcript,
                        "language": detected_lang or sarvam_lang,
                        "provider": "sarvam",
                        "model": self.model
                    }
                else:
                    logger.warning(
                        f"[SarvamSpeechProvider] Empty transcript returned by Sarvam API. Duration={elapsed}s. Raw: {res_data}"
                    )
                    return {
                        "success": False,
                        "error": "Voice transcription could not be completed. Please try again or enter your complaint using text."
                    }

            elif response.status_code == 401:
                logger.error(
                    f"[SarvamSpeechProvider] Unauthorized request (401). Check SARVAM_API_KEY. Duration={elapsed}s"
                )
                return {
                    "success": False,
                    "error": "Voice transcription could not be completed. Please try again or enter your complaint using text."
                }
            elif response.status_code == 429:
                logger.error(f"[SarvamSpeechProvider] Sarvam AI API Rate limit exceeded (429). Duration={elapsed}s")
                return {
                    "success": False,
                    "error": "Voice transcription service is currently busy. Please try again shortly or enter your complaint using text."
                }
            else:
                logger.error(
                    f"[SarvamSpeechProvider] Sarvam API HTTP error status={response.status_code}. "
                    f"Response preview: {response.text[:300]}"
                )
                return {
                    "success": False,
                    "error": "Voice transcription could not be completed. Please try again or enter your complaint using text."
                }

        except requests.exceptions.Timeout:
            logger.error("[SarvamSpeechProvider] Transcription request timed out after 30 seconds.")
            return {
                "success": False,
                "error": "Voice transcription timed out. Please try again or enter your complaint using text."
            }
        except requests.exceptions.RequestException as req_err:
            logger.error(f"[SarvamSpeechProvider] RequestException connecting to Sarvam AI API: {req_err}", exc_info=True)
            return {
                "success": False,
                "error": "Voice transcription could not be completed. Please try again or enter your complaint using text."
            }
        except Exception as err:
            logger.error(f"[SarvamSpeechProvider] Unexpected error during Sarvam STT transcription: {err}", exc_info=True)
            return {
                "success": False,
                "error": "Voice transcription could not be completed. Please try again or enter your complaint using text."
            }
