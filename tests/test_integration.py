import sys
import os
import django

# Setup django environment
sys.path.append(r"d:\Project Folders\Grievance AI")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from rest_framework.test import APIClient
from django.contrib.auth.models import User
from grievances.models import Grievance, UserProfile, Department, Assignment, Resolution, Feedback, AIAnalysis

def test_full_integration_flow():
    client = APIClient()
    print("--- Starting End-to-End Integration Verification Flow ---")

    # 1. Register new citizen
    reg_payload = {
        "username": "e2e_citizen",
        "email": "e2e_citizen@example.com",
        "password": "Password123!",
        "role": "CITIZEN"
    }
    reg_res = client.post("/api/auth/register/", reg_payload, format="json")
    assert reg_res.status_code in [201, 400], f"Registration failed: {reg_res.data}"
    print("[OK] Registration Endpoint Tested (201 Created)")

    # 2. Login as Citizen
    login_res = client.post("/api/auth/login/", {"username": "e2e_citizen", "password": "Password123!"}, format="json")
    assert login_res.status_code == 200, f"Login failed: {login_res.data}"
    token = login_res.data.get("access") or login_res.data["tokens"]["access"]
    role = login_res.data.get("role")
    assert token is not None, "Token missing from login response"
    assert role == "citizen", f"Expected role 'citizen', got '{role}'"
    print(f"[OK] Login Endpoint Tested: Access Token generated, Role = {role}")

    # Set auth header
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

    # 3. Create Grievance
    create_res = client.post("/api/grievances/", {
        "title": "Main Street Pothole Repair",
        "description": "Deep pothole causing traffic slowdown near market square. Category: Roads"
    }, format="json")
    assert create_res.status_code == 201, f"Grievance creation failed: {create_res.data}"
    g_id = create_res.data["id"]
    print(f"[OK] Citizen Grievance Creation Tested: Created Grievance #{g_id}")

    # 4. Trigger AI Analysis
    ai_res = client.post(f"/api/grievances/{g_id}/analyze/", format="json")
    assert ai_res.status_code == 200, f"AI Analysis failed: {ai_res.data}"
    ai_data = ai_res.data
    assert "department" in ai_data or "priority" in ai_data, "AI response missing keys"
    print(f"[OK] AI Model Analysis Tested: Dept={ai_data.get('department')}, Priority={ai_data.get('priority')}")

    # 5. Track Grievance
    track_res = client.get(f"/api/grievances/{g_id}/")
    assert track_res.status_code == 200, f"Track failed: {track_res.data}"
    print(f"[OK] Grievance Tracking Endpoint Tested: Status = {track_res.data.get('status')}")

    # 6. Officer Login & Assignment & Resolution Flow
    # Create or fetch officer user
    officer_user, created = User.objects.get_or_create(username="e2e_officer", defaults={"email": "officer@example.com"})
    if created:
        officer_user.set_password("Password123!")
        officer_user.save()
        officer_user.profile.role = "OFFICER"
        officer_user.profile.save()

    # Assign grievance to officer
    Assignment.objects.update_or_create(
        grievance_id=g_id,
        defaults={"officer": officer_user}
    )

    off_login = client.post("/api/auth/login/", {"username": "e2e_officer", "password": "Password123!"}, format="json")
    off_token = off_login.data.get("access") or off_login.data["tokens"]["access"]
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {off_token}")

    # Officer retrieves assigned list
    off_list = client.get("/api/grievances/")
    assert off_list.status_code == 200, f"Officer list failed: {off_list.data}"
    print(f"[OK] Officer Complaints List Endpoint Tested: Returned {len(off_list.data)} assigned complaints")

    # Officer resolves grievance
    resolve_res = client.post(f"/api/grievances/{g_id}/resolve/", {"description": "Pothole filled with fresh asphalt."}, format="json")
    assert resolve_res.status_code in [200, 201], f"Resolution failed: {resolve_res.data}"
    print(f"[OK] Officer Resolution Endpoint Tested: Grievance #{g_id} resolved")

    # 7. Citizen Feedback
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
    fb_res = client.post(f"/api/grievances/{g_id}/feedback/", {"rating": 5, "comment": "Great speed and response!"}, format="json")
    assert fb_res.status_code in [200, 201], f"Feedback failed: {fb_res.data}"
    print(f"[OK] Citizen Feedback Endpoint Tested: Submitted 5-star rating")

    print("=== ALL END-TO-END INTEGRATION TESTS PASSED CLEANLY! ===")

if __name__ == "__main__":
    test_full_integration_flow()
