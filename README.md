# NIRNAY AI — Evidence-Grounded Civic Grievance Triage & Participatory Budgeting Platform

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Framework: Django 5.0](https://img.shields.io/badge/Backend-Django_5.0-green.svg)](https://www.djangoproject.com/)
[![Microservice: FastAPI](https://img.shields.io/badge/Inference_Layer-FastAPI-009688.svg)](https://fastapi.tiangolo.com/)
[![UI: Vanilla CSS & JS](https://img.shields.io/badge/Frontend-Vanilla_HTML5%2FCSS3-orange.svg)]()

NIRNAY AI is a Smart India Hackathon (SIH) prototype platform designed to provide evidence-grounded civic grievance triage, automated location extraction, concise complaint understanding, multilingual voice/text support, resolution verification, and participatory budgeting.

---

## Key System Features

- **Model 1 — Address / Location Model**: Identifies and extracts address or location information (streets, landmarks, sectors, wards) from complaint text using spaCy Named Entity Recognition (`en_core_web_sm`).
- **Model 2 — Complaint Sentence / Title Model**: Transforms long citizen complaint text into a clear, concise 1-sentence issue description and 3–5 word title using HuggingFace FLAN-T5 (`google/flan-t5-base`) & KeyBERT.
- **FastAPI AI Inference Layer**: Microservice architecture connecting Django to trained ML models via REST endpoints with fallback error handling.
- **Multilingual Support**: Centralized global header language dropdown supporting 11 Indian and global languages with native script badges (English, Hindi, Odia, Bengali, Marathi, Tamil, Telugu, Kannada, Malayalam, Gujarati, Punjabi).
- **Voice Pipeline**: Multilingual speech-to-text integration supporting voice complaint dictation and editable transcription.
- **Evidence-Grounded Resolution**: Officer resolution workflow requiring before/after evidence uploads, action remarks, and timestamps.
- **Citizen Verification & Reopen Workflow**: Citizens review resolution evidence, confirm resolution, submit feedback, or reopen grievances with mandatory reasoning.
- **Public Works & Participatory Budgeting**: Recurring grievance pattern detection leading to civic proposals, community prioritization, and public project tracking.
- **Automated PDF Export**: Generation of official grievance PDF reports with timeline, status history, location details, and resolution summary.

---

## System Architecture

```mermaid
graph TD
    User[Citizen / Officer / Public] --> Frontend[NIRNAY AI Web Portal]
    Frontend --> Django[Django Backend API :8000]
    Django --> DB[(SQLite / PostgreSQL)]
    Django --> FastAPI[FastAPI AI Microservice :8001]
    FastAPI --> Model1[Model 1: Address Extraction - spaCy NER]
    FastAPI --> Model2[Model 2: Complaint Sentence Generation - FLAN-T5 + KeyBERT]
    Django --> STT[Sarvam / Bhashini Voice STT Provider]
```

---

## Installation & Setup Guide

### 1. Prerequisites
- Python 3.10+
- Pip & Virtualenv

### 2. Environment Configuration
Clone the repository and copy the environment template:
```bash
cp .env.example .env
```

Ensure `.env` contains the required settings:
```env
FASTAPI_AI_URL=http://127.0.0.1:8001
SARVAM_API_KEY=your_sarvam_api_key_here
```

### 3. Install Dependencies
```bash
python -m venv venv
# On Windows:
.\venv\Scripts\activate
# On Linux/macOS:
source venv/bin/activate

pip install -r requirements.txt
pip install -r requirements-models.txt
```

### 4. Database Setup & Seeding
```bash
python manage.py migrate
python scratch/seed_demo_setup.py
python scratch/seed_public_works_demo.py
```

---

## Running the Platform

### Step 1: Launch FastAPI AI Microservice (Port 8001)
```bash
python -m uvicorn fastapi_app.main:app --host 127.0.0.1 --port 8001 --reload
```
*FastAPI API documentation will be available at `http://127.0.0.1:8001/docs`.*

### Step 2: Launch Django Backend Application (Port 8000)
```bash
python manage.py runserver 8000
```
*Access the web application at `http://127.0.0.1:8000` or open `frontend/index.html`.*

---

## Demonstration Credentials

| Role | Username | Password | Purpose |
| :--- | :--- | :--- | :--- |
| **Admin** | `admin` | `Password123!` | System administration, AI monitoring, analytics |
| **Citizen** | `demo.citizen` | `Password123!` | Submitting complaints, tracking, verifying resolutions |
| **Officer (Roads)** | `roads.officer` | `Password123!` | Department officer dashboard & resolution workflow |
| **Officer (Electricity)**| `electricity.officer` | `Password123!` | Department officer dashboard & resolution workflow |
| **Officer (Water)** | `water.officer` | `Password123!` | Department officer dashboard & resolution workflow |

---

## Testing & Verification

Run the Django automated test suite (113 test cases):
```bash
python manage.py test
```

Run the AI Model & Workflow Verification script:
```bash
python scratch/test_all_requirements.py
```

---

## License & Notice
This project is developed for the Smart India Hackathon (SIH) prototype demonstration. All government budget figures and department allocations displayed in demo modes are simulated prototype data.
