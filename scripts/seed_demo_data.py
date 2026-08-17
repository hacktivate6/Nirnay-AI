import os
import sys
import django

# Setup Django environment
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from django.core.management import call_command

if __name__ == "__main__":
    print("Executing NIRNAY AI seed_demo_data command...")
    call_command("seed_demo_data")
