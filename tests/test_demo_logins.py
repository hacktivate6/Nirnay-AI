import os
import sys
import django

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from django.contrib.auth import authenticate
from django.contrib.auth.models import User

ACCOUNTS_TO_TEST = [
    ("sanjay.kulkarni.nirnay", "Nirnay@SIH2026", "ADMIN"),
    ("aarav.sharma.nirnay", "Nirnay@SIH2026", "CITIZEN"),
    ("priya.nair.nirnay", "Nirnay@SIH2026", "CITIZEN"),
    ("rahul.verma.nirnay", "Nirnay@SIH2026", "CITIZEN"),
    ("ananya.iyer.nirnay", "Nirnay@SIH2026", "CITIZEN"),
    ("rajiv.mehta.nirnay", "Nirnay@SIH2026", "OFFICER"),
    ("neha.kapoor.nirnay", "Nirnay@SIH2026", "OFFICER"),
    ("arjun.rao.nirnay", "Nirnay@SIH2026", "OFFICER"),
    ("kavya.menon.nirnay", "Nirnay@SIH2026", "OFFICER"),
    ("vikram.singh.nirnay", "Nirnay@SIH2026", "OFFICER"),
    ("sunita.nayak.nirnay", "Nirnay@SIH2026", "OFFICER"),
    ("rajeshwari.joshi.nirnay", "Nirnay@SIH2026", "OFFICER"),
    ("deepak.verma.nirnay", "Nirnay@SIH2026", "OFFICER"),
    ("amit.bhatia.nirnay", "Nirnay@SIH2026", "OFFICER"),
    ("alok.deshmukh.nirnay", "Nirnay@SIH2026", "OFFICER"),
    ("smita.mukherjee.nirnay", "Nirnay@SIH2026", "OFFICER"),
]

print("=== NIRNAY AI DEMO ACCOUNT AUTHENTICATION VERIFICATION ===")
passed_count = 0
for username, password, expected_role in ACCOUNTS_TO_TEST:
    user = authenticate(username=username, password=password)
    assert user is not None, f"FAILED to authenticate user '{username}'!"
    role = user.profile.role
    assert role == expected_role, f"Role mismatch for '{username}': expected {expected_role}, got {role}"
    dept_str = user.profile.department.name if user.profile.department else "N/A"
    print(f"[AUTH OK] Username: {username:<24} | Role: {role:<7} | Dept: {dept_str}")
    passed_count += 1

print(f"\n======================================================================")
print(f"SUCCESS: {passed_count}/{len(ACCOUNTS_TO_TEST)} DEMO ACCOUNTS AUTHENTICATED SUCCESSFULLY!")
print(f"======================================================================")
