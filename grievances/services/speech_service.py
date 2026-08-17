import os
import re
import logging
import tempfile
import subprocess

from .sarvam_provider import SarvamSpeechProvider, SARVAM_LANGUAGE_MAPPING

logger = logging.getLogger(__name__)

# Configure pydub to use imageio_ffmpeg executable if available
try:
    import pydub
    import imageio_ffmpeg
    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    if ffmpeg_exe and os.path.exists(ffmpeg_exe):
        pydub.AudioSegment.converter = ffmpeg_exe
except Exception as e:
    logger.warning(f"Could not configure imageio_ffmpeg for pydub: {e}")


LANGUAGE_MAPPING = SARVAM_LANGUAGE_MAPPING


def _convert_to_pcm_wav(input_path):
    """
    Converts any input audio file (WAV, MP3, M4A, WEBM, OGG, FLAC)
    into standard 16-bit 16kHz mono WAV format using imageio_ffmpeg / pydub.
    Preserves audio upload pipeline for browser WebM/Opus recordings.
    """
    tmp_out = tempfile.NamedTemporaryFile(delete=False, suffix=".wav")
    wav_path = tmp_out.name
    tmp_out.close()

    # 1. Try direct ffmpeg subprocess conversion via imageio_ffmpeg
    try:
        import imageio_ffmpeg
        ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
        if ffmpeg_exe and os.path.exists(ffmpeg_exe):
            cmd = [ffmpeg_exe, "-y", "-i", input_path, "-acodec", "pcm_s16le", "-ar", "16000", "-ac", "1", wav_path]
            res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30)
            if res.returncode == 0 and os.path.exists(wav_path) and os.path.getsize(wav_path) > 0:
                return wav_path
    except Exception as ffmpeg_err:
        logger.warning(f"Direct ffmpeg conversion warning: {ffmpeg_err}")

    # 2. Fallback to pydub
    try:
        import pydub
        ext = os.path.splitext(input_path)[1].lower().lstrip(".") or "webm"
        try:
            audio = pydub.AudioSegment.from_file(input_path)
        except Exception:
            audio = pydub.AudioSegment.from_file(input_path, format=ext)

        audio = audio.set_frame_rate(16000).set_channels(1)
        audio.export(wav_path, format="wav")
        return wav_path
    except Exception as e:
        if os.path.exists(wav_path):
            try:
                os.remove(wav_path)
            except Exception:
                pass
        raise e


class SpeechService:
    """
    Core speech recognition orchestration service for Nirnay AI.
    Routes transcription requests to modular Sarvam AI speech provider (SarvamSpeechProvider).
    """

    @classmethod
    def transcribe(cls, audio_path, language="auto", mode="transcribe"):
        """
        Transcribes spoken voice audio file (.wav, .mp3, .ogg, .flac, .webm, .m4a) into text transcript.
        Converts input audio to PCM WAV and routes through Sarvam AI Speech Provider (Saaras v3).
        """
        if not audio_path or not os.path.exists(audio_path):
            return {
                "success": False,
                "error": "Audio file not found or path is invalid."
            }

        converted_wav = None

        try:
            # Step 1: Convert input audio (WebM/Opus, MP3, etc.) to 16kHz PCM WAV
            try:
                converted_wav = _convert_to_pcm_wav(audio_path)
                target_wav = converted_wav
            except Exception as conv_err:
                logger.warning(f"Audio conversion failed, using original file path: {conv_err}")
                target_wav = audio_path

            # Step 2: Invoke modular Sarvam AI speech provider
            provider = SarvamSpeechProvider()
            result = provider.transcribe(target_wav, language=language, mode=mode)

            return result

        except Exception as e:
            logger.error(f"[SpeechService] Exception during transcription: {e}", exc_info=True)
            return {
                "success": False,
                "error": "Voice transcription could not be completed. Please try again or enter your complaint using text."
            }
        finally:
            if converted_wav and os.path.exists(converted_wav):
                try:
                    os.remove(converted_wav)
                except Exception:
                    pass


def transcribe_audio_file(audio_path, language="auto"):
    """
    Backwards-compatible wrapper function for SpeechService.transcribe(...)
    """
    return SpeechService.transcribe(audio_path, language=language)
