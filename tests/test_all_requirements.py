import os
import sys
import django
import json
import logging

# Setup Django environment
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from django.contrib.auth.models import User
from grievances.models import Grievance, Location, AIAnalysis, Department, StatusHistory
from grievances.services.ai_service import run_ai_analysis_for_grievance, call_fastapi_address_extraction, call_fastapi_title_and_sentence_generation
from fastapi_app.main import extract_address, generate_title, AddressRequest, ComplaintSentenceRequest

print("=" * 70)
print("NIRNAY AI — AI MODEL & WORKFLOW VERIFICATION SUITE")
print("=" * 70)

# Create test user
user, _ = User.objects.get_or_create(username="test_citizen_ai", defaults={"email": "citizen@test.com"})

# ----------------------------------------------------------------------
# TEST 1: Complaint Sentence / Title Model
# ----------------------------------------------------------------------
print("\n[TEST 1] Complaint Sentence & Title Model Integration...")

long_description = (
    "Since last Monday, the street lights near the government high school on M.G. Road "
    "in Ward 12 have completely stopped working. It is creating a major safety hazard for "
    "students and residents walking back home in the evening. Kindly repair the street lights as soon as possible."
)

# Test direct FastAPI endpoint logic
req1 = ComplaintSentenceRequest(text=long_description)
res1 = generate_title(req1)

print(f"Original Description: '{long_description}'")
print(f"Generated Sentence (Summary): '{res1.summary}'")
print(f"Generated Title: '{res1.title}'")
print(f"Core Issue: '{res1.core_issue}'")
print(f"Keywords: {res1.keywords}")

assert res1.summary, "Summary generation failed!"
assert res1.title, "Title generation failed!"

# Test Django persistence & isolation
g1 = Grievance.objects.create(
    citizen=user,
    title="",
    description=long_description
)

run_ai_analysis_for_grievance(g1)
g1.refresh_from_db()
ai_ans = getattr(g1, "ai_analysis", None)

print("\nVerifying Django DB Persistence:")
print(f"Grievance ID: #{g1.id} ({g1.grievance_number})")
print(f"Preserved Original Description: '{g1.description}'")
print(f"AI Analysis Issue Title: '{ai_ans.issue_title}'")
print(f"AI Analysis Summary Sentence: '{ai_ans.summary}'")

assert g1.description == long_description, "CRITICAL ERROR: Original citizen description was modified!"
assert ai_ans is not None, "AIAnalysis object was not created!"
assert ai_ans.summary, "AIAnalysis summary sentence is empty!"

print("--> TEST 1 PASSED SUCCESSFULLY! Original text strictly preserved separately.")

# ----------------------------------------------------------------------
# TEST 2: Address / Location Extraction Model
# ----------------------------------------------------------------------
print("\n[TEST 2] Address / Location Extraction Model Integration...")

complaint_with_location = "Huge pothole blocking traffic opposite City Hospital on Airport Road near Sector 5."

req2 = AddressRequest(text=complaint_with_location)
res2 = extract_address(req2)

print(f"Complaint Text: '{complaint_with_location}'")
print(f"Extracted Address: '{res2.extracted_address}'")
print(f"Detected Entities: {res2.entities}")

# Test Django location flow (Manual address provided should NOT be overwritten)
g2 = Grievance.objects.create(
    citizen=user,
    title="Pothole Issue",
    description=complaint_with_location
)

manual_location = Location.objects.create(
    grievance=g2,
    address="Exact GPS Pin Location: 20.2961° N, 85.8245° E (Sector 5, Airport Road)",
    latitude=20.2961000,
    longitude=85.8245000
)

run_ai_analysis_for_grievance(g2)
g2.refresh_from_db()
manual_location.refresh_from_db()

print("\nVerifying Manual & GPS Location Preservation:")
print(f"Preserved Manual/GPS Location Address: '{manual_location.address}'")
print(f"Latitude: {manual_location.latitude}, Longitude: {manual_location.longitude}")

assert float(manual_location.latitude) == 20.2961, "GPS Latitude was corrupted!"
assert "Sector 5, Airport Road" in manual_location.address, "Manual location address was erased!"

print("--> TEST 2 PASSED SUCCESSFULLY! Manual location & GPS preserved.")

# ----------------------------------------------------------------------
# TEST 3: Global Language Selector UI & i18n Dictionary
# ----------------------------------------------------------------------
print("\n[TEST 3] Global Language Dropdown & Multilingual Verification...")

from django.conf import settings

i18n_path = os.path.join(settings.BASE_DIR, "frontend", "js", "i18n.js")
with open(i18n_path, "r", encoding="utf-8") as f:
    i18n_content = f.read()

languages = ["en", "hi", "or", "bn", "mr", "ta", "te", "kn", "ml", "gu", "pa"]
for lang in languages:
    assert f'code: "{lang}"' in i18n_content, f"Language code '{lang}' missing in i18n.js!"

assert "nirnay-lang-select" in i18n_content, "Global header language dropdown class missing!"
print(f"Verified all {len(languages)} languages (EN, HI, OR, BN, MR, TA, TE, KN, ML, GU, PA) in header dropdown framework.")

print("--> TEST 3 PASSED SUCCESSFULLY!")

# ----------------------------------------------------------------------
# SUMMARY REPORT
# ----------------------------------------------------------------------
print("\n" + "=" * 70)
print("ALL TESTS PASSED! AI MODELS, FASTAPI INTEGRATION & WORKFLOWS VERIFIED.")
print("=" * 70)
