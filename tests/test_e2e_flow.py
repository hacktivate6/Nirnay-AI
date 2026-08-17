import os
import sys
import tempfile
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
import django
django.setup()

from gtts import gTTS
from grievances.services.speech_service import SpeechService, transcribe_audio_file
from grievances.models import Grievance
from grievances.services.ai_service import run_ai_analysis_for_grievance


def test_english_voice_transcription():
    print("\n--- 1. Testing Real English Voice Transcription with Sarvam AI (Saaras v3) ---")
    text = "There is a dangerous pothole near the government school and many people are falling there."
    
    with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tmp:
        mp3_path = tmp.name

    try:
        tts = gTTS(text=text, lang="en")
        tts.save(mp3_path)
        print(f"Generated English speech audio sample: {mp3_path} ({os.path.getsize(mp3_path)} bytes)")

        result = SpeechService.transcribe(mp3_path, language="en")
        print("Sarvam API Response (English):", result)

        assert result.get("success") is True, f"English transcription failed: {result}"
        assert result.get("provider") == "sarvam", "Provider must be sarvam"
        assert result.get("transcript"), "Transcript must not be empty"
        print("[PASS] ENGLISH VOICE TRANSCRIPTION SUCCESS")
        return result.get("transcript")
    finally:
        if os.path.exists(mp3_path):
            os.remove(mp3_path)


def test_hindi_voice_transcription():
    print("\n--- 2. Testing Real Hindi Voice Transcription with Sarvam AI (Saaras v3) ---")
    text = "सरकारी स्कूल के पास एक बहुत बड़ा और खतरनाक गड्ढा है जिससे लोग गिर रहे हैं।"
    
    with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tmp:
        mp3_path = tmp.name

    try:
        tts = gTTS(text=text, lang="hi")
        tts.save(mp3_path)
        print(f"Generated Hindi speech audio sample: {mp3_path} ({os.path.getsize(mp3_path)} bytes)")

        result = SpeechService.transcribe(mp3_path, language="hi")
        print(f"Sarvam API Response (Hindi) - Success: {result.get('success')}, Lang: {result.get('language')}, Provider: {result.get('provider')}, Model: {result.get('model')}, Transcript length: {len(result.get('transcript', ''))}")

        assert result.get("success") is True, f"Hindi transcription failed: {result}"
        assert result.get("provider") == "sarvam", "Provider must be sarvam"
        assert result.get("transcript"), "Transcript must not be empty"
        print("[PASS] HINDI VOICE TRANSCRIPTION SUCCESS")
        return result.get("transcript")
    finally:
        if os.path.exists(mp3_path):
            os.remove(mp3_path)


def test_voice_to_grievance_pipeline(transcript_en):
    print("\n--- 3. Testing Voice Transcript -> Grievance Creation -> AI Pipeline ---")
    from django.contrib.auth.models import User
    citizen_user, _ = User.objects.get_or_create(username="test_citizen_e2e", defaults={"email": "e2e@example.com"})

    description = transcript_en
    # Title is not copied from transcript directly; auto-generated summary or concise title
    title = "Dangerous pothole near government school"

    grievance = Grievance.objects.create(
        citizen=citizen_user,
        title=title,
        description=description,
        status="SUBMITTED",
        privacy="PUBLIC"
    )
    print(f"Created Grievance ID: {grievance.id}, Ref: {grievance.grievance_number}")

    # Trigger NIRNAY AI Decision Support analysis
    ai_analysis = run_ai_analysis_for_grievance(grievance)
    print("AI Analysis Output - Department:", ai_analysis.department.name, "| Priority:", ai_analysis.priority, "| Confidence:", ai_analysis.confidence)

    assert ai_analysis.department or getattr(ai_analysis, "department_id", None), "AI must classify department"
    assert ai_analysis.priority, "AI must predict priority"
    print("[PASS] VOICE TO GRIEVANCE PIPELINE SUCCESS")


if __name__ == "__main__":
    try:
        transcript_en = test_english_voice_transcription()
        transcript_hi = test_hindi_voice_transcription()
        test_voice_to_grievance_pipeline(transcript_en)
        print("\n==========================================")
        print("ALL REAL VOICE E2E TESTS PASSED SUCCESSFULLY!")
        print("==========================================")
    except Exception as e:
        print(f"\n[FAIL] REAL VOICE E2E TEST FAILED: {e}")
        sys.exit(1)
