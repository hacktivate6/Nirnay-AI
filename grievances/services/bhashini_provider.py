import os
import base64
import logging
import requests
from django.conf import settings

logger = logging.getLogger(__name__)

# Configurable language mapping for Bhashini ASR service
BHASHINI_LANGUAGE_MAPPING = {
    "en": "en",
    "hi": "hi",
    "or": "or",
    "bn": "bn",
    "mr": "mr",
    "ta": "ta",
    "te": "te",
    "gu": "gu",
    "kn": "kn",
    "ml": "ml",
    "pa": "pa",
    "auto": "hi",
}


class BhashiniSpeechProvider:
    """
    Modular Speech Provider for Bhashini Multilingual ASR API.
    Interacts with Bhashini backend API using server-side environment credentials.
    """

    def __init__(self, api_key=None, endpoint=None):
        self.api_key = api_key or os.environ.get("BHASHINI_API_KEY") or getattr(settings, "BHASHINI_API_KEY", None)
        self.endpoint = endpoint or os.environ.get("BHASHINI_ASR_ENDPOINT") or getattr(
            settings, "BHASHINI_ASR_ENDPOINT", "https://api.bhashini.gov.in/asr"
        )

    def transcribe(self, audio_file_path, language="hi"):
        """
        Transcribes an audio file into text using Bhashini ASR service.

        :param audio_file_path: Path to local audio file (.wav, .webm, .mp3, etc.)
        :param language: Standard language code ('hi', 'en', 'or', 'bn', 'mr', 'ta', 'te', etc.)
        :return: dict with keys 'success', 'transcript'/'error', 'language', 'provider'
        """
        # Step 1: Credentials verification
        if not self.api_key:
            logger.warning("[BhashiniSpeechProvider] BHASHINI_API_KEY environment variable is not configured.")
            return {
                "success": False,
                "error": "BHASHINI credentials are required.",
                "credentials_required": True
            }

        # Step 2: Validate audio file existence
        if not audio_file_path or not os.path.exists(audio_file_path):
            logger.error(f"[BhashiniSpeechProvider] Audio file not found at path: {audio_file_path}")
            return {
                "success": False,
                "error": "Voice transcription could not be completed. Please try again or enter your complaint using text."
            }

        # Step 3: Resolve language mapping
        lang_key = (language or "auto").lower().split("-")[0]
        bhashini_lang = BHASHINI_LANGUAGE_MAPPING.get(lang_key, BHASHINI_LANGUAGE_MAPPING.get("auto", "hi"))

        try:
            # Read and base64-encode audio file
            with open(audio_file_path, "rb") as f:
                audio_bytes = f.read()

            audio_base64 = base64.b64encode(audio_bytes).decode("utf-8")

            # Prepare HTTP request headers and payload
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }

            payload = {
                "audio_content": audio_base64,
                "language": bhashini_lang
            }

            logger.info(f"[BhashiniSpeechProvider] Sending ASR request to {self.endpoint} for language '{bhashini_lang}' (size: {len(audio_bytes)} bytes)")

            response = requests.post(self.endpoint, json=payload, headers=headers, timeout=30)

            if response.status_code == 200:
                try:
                    res_data = response.json()
                except Exception as parse_err:
                    logger.error(f"[BhashiniSpeechProvider] Failed to parse JSON response: {parse_err}. Response text: {response.text[:200]}")
                    return {
                        "success": False,
                        "error": "Voice transcription could not be completed. Please try again or enter your complaint using text."
                    }

                # Extract transcript from various potential Bhashini API response formats
                transcript_text = None
                if isinstance(res_data, dict):
                    transcript_text = res_data.get("transcript") or res_data.get("text") or res_data.get("sourceText")
                    if not transcript_text and "data" in res_data and isinstance(res_data["data"], dict):
                        transcript_text = res_data["data"].get("transcript") or res_data["data"].get("text")
                    if not transcript_text and "pipelineResponse" in res_data and isinstance(res_data["pipelineResponse"], list):
                        try:
                            transcript_text = res_data["pipelineResponse"][0]["output"][0]["source"]
                        except (KeyError, IndexError, TypeError):
                            pass
                    if not transcript_text and "output" in res_data and isinstance(res_data["output"], list):
                        try:
                            transcript_text = res_data["output"][0]["source"]
                        except (KeyError, IndexError, TypeError):
                            pass
                elif isinstance(res_data, str):
                    transcript_text = res_data

                if transcript_text and str(transcript_text).strip():
                    cleaned_transcript = str(transcript_text).strip()
                    logger.info(f"[BhashiniSpeechProvider] ASR transcription successful (length: {len(cleaned_transcript)})")
                    return {
                        "success": True,
                        "transcript": cleaned_transcript,
                        "language": bhashini_lang,
                        "provider": "bhashini"
                    }
                else:
                    logger.warning(f"[BhashiniSpeechProvider] Empty transcript returned from API. Raw payload: {res_data}")
                    return {
                        "success": False,
                        "error": "Voice transcription could not be completed. Please try again or enter your complaint using text."
                    }

            else:
                logger.error(f"[BhashiniSpeechProvider] API call failed with status code {response.status_code}. Response: {response.text[:300]}")
                return {
                    "success": False,
                    "error": "Voice transcription could not be completed. Please try again or enter your complaint using text."
                }

        except requests.exceptions.RequestException as req_err:
            logger.error(f"[BhashiniSpeechProvider] Network or HTTP request error: {req_err}", exc_info=True)
            return {
                "success": False,
                "error": "Voice transcription could not be completed. Please try again or enter your complaint using text."
            }
        except Exception as err:
            logger.error(f"[BhashiniSpeechProvider] Unexpected error during Bhashini transcription: {err}", exc_info=True)
            return {
                "success": False,
                "error": "Voice transcription could not be completed. Please try again or enter your complaint using text."
            }
