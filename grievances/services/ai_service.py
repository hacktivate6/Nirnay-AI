import os
import re
import joblib
import logging
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from django.conf import settings
from ..models import AIAnalysis, Department, GrievanceRelation, Grievance, StatusHistory, Location

logger = logging.getLogger(__name__)


# Set environment variables for numpy/joblib multithreading on Windows CPU
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

MODELS_DIR = os.path.join(settings.BASE_DIR, "ai_models")

_cached_models = {}

def get_ai_models():
    """
    Lazy load and cache model pickle objects.
    """
    if _cached_models:
        return _cached_models

    dept_model_path = os.path.join(MODELS_DIR, "department_classification", "department_model.pkl")
    dept_tfidf_path = os.path.join(MODELS_DIR, "department_classification", "department_tfidf.pkl")

    prio_model_path = os.path.join(MODELS_DIR, "priority_prediction", "priority_model.pkl")
    prio_tfidf_path = os.path.join(MODELS_DIR, "priority_prediction", "priority_tfidf.pkl")

    dup_tfidf_path = os.path.join(MODELS_DIR, "duplicate_detection", "duplicate_tfidf.pkl")
    dup_vectors_path = os.path.join(MODELS_DIR, "duplicate_detection", "duplicate_vectors.pkl")

    sem_tfidf_path = os.path.join(MODELS_DIR, "semantic_similarity", "semantic_tfidf.pkl")
    sem_vectors_path = os.path.join(MODELS_DIR, "semantic_similarity", "semantic_vectors.pkl")

    _cached_models["dept_model"] = joblib.load(dept_model_path)
    _cached_models["dept_tfidf"] = joblib.load(dept_tfidf_path)

    _cached_models["prio_model"] = joblib.load(prio_model_path)
    _cached_models["prio_tfidf"] = joblib.load(prio_tfidf_path)

    _cached_models["dup_tfidf"] = joblib.load(dup_tfidf_path)
    _cached_models["dup_vectors"] = joblib.load(dup_vectors_path)

    _cached_models["sem_tfidf"] = joblib.load(sem_tfidf_path)
    _cached_models["sem_vectors"] = joblib.load(sem_vectors_path)

    return _cached_models


def extract_ocr_text_from_attachment(attachment_path):
    """
    Runs EasyOCR on image attachment file if easyocr is installed.
    """
    try:
        import easyocr
        reader = easyocr.Reader(["en"], gpu=False)
        results = reader.readtext(attachment_path)
        extracted = " ".join([r[1] for r in results])
        cleaned = re.sub(r"\s+", " ", extracted).strip()
        return cleaned
    except Exception as e:
        # Fallback if easyocr image fails or cannot load
        return ""


def extract_keywords(text, max_keywords=5):
    """
    Simple keyword extraction from text based on word frequency and length.
    """
    stopwords = set([
        "the", "and", "is", "in", "to", "of", "for", "with", "a", "an", "at", "by", "from",
        "about", "against", "this", "that", "these", "those", "are", "was", "were", "been",
        "has", "have", "had", "doing", "does", "did", "please", "issue", "problem", "report",
        "complaint", "regarding", "facing", "facing", "area", "locality", "kindly", "resolve"
    ])
    words = re.findall(r"\b[a-zA-Z]{4,}\b", text.lower())
    filtered = [w for w in words if w not in stopwords]
    freq = {}
    for w in filtered:
        freq[w] = freq.get(w, 0) + 1
    sorted_words = sorted(freq.keys(), key=lambda w: freq[w], reverse=True)
    return sorted_words[:max_keywords]


from .translation_service import normalize_and_translate_text
import requests

FASTAPI_AI_URL = getattr(settings, "FASTAPI_AI_URL", os.getenv("FASTAPI_AI_URL", "http://127.0.0.1:8001"))


def call_fastapi_address_extraction(text, provided_address=""):
    """
    Calls MODEL 1 — Address / Location Model on FastAPI inference layer.
    Extracts address / location entities from complaint text.
    """
    try:
        url = f"{FASTAPI_AI_URL.rstrip('/')}/api/v1/extract-address"
        resp = requests.post(url, json={"text": text, "provided_address": provided_address}, timeout=3)
        if resp.status_code == 200:
            data = resp.json()
            return {
                "status": "success",
                "extracted_address": data.get("extracted_address", ""),
                "entities": data.get("entities", []),
                "confidence": data.get("confidence", 0.0)
            }
    except Exception as e:
        logger.warning(f"FastAPI Address Model call failed (using fallback): {e}")

    # Fallback spaCy / Regex Address Extraction if FastAPI is starting or unreachable
    entities = []
    address_parts = []
    try:
        import spacy
        nlp = spacy.load("en_core_web_sm")
        doc = nlp(text)
        for ent in doc.ents:
            if ent.label_ in ["GPE", "LOC", "FAC", "ORG"]:
                entities.append(ent.text)
                if ent.text.lower() not in [p.lower() for p in address_parts]:
                    address_parts.append(ent.text)
    except Exception:
        pass

    extracted_addr = ", ".join(address_parts) if address_parts else ""
    return {
        "status": "fallback",
        "extracted_address": extracted_addr,
        "entities": entities,
        "confidence": 0.5 if extracted_addr else 0.0
    }


def reverse_geocode_coordinates(latitude, longitude):
    """
    Resolves GPS latitude and longitude coordinates to a human-readable street address
    via FastAPI microservice or direct Nominatim fallback.
    """
    try:
        lat = float(latitude)
        lng = float(longitude)
    except (ValueError, TypeError):
        return {
            "status": "invalid_input",
            "address": "",
            "message": "Invalid latitude or longitude coordinates."
        }

    # 1. Primary: FastAPI microservice reverse geocoding
    try:
        url = f"{FASTAPI_AI_URL.rstrip('/')}/api/v1/reverse-geocode"
        resp = requests.post(url, json={"latitude": lat, "longitude": lng}, timeout=6)
        if resp.status_code == 200:
            data = resp.json()
            if data.get("address"):
                return {
                    "status": "success",
                    "address": data.get("address"),
                    "latitude": lat,
                    "longitude": lng
                }
    except Exception as e:
        logger.warning(f"FastAPI reverse geocoding endpoint failed (using direct fallback): {e}")

    # 2. Fallback: Direct OpenStreetMap Nominatim call with proper headers
    try:
        url = f"https://nominatim.openstreetmap.org/reverse?format=jsonv2&lat={lat}&lon={lng}"
        headers = {"User-Agent": "GrievanceAI-App/1.0", "Accept-Language": "en"}
        resp = requests.get(url, headers=headers, timeout=6)
        if resp.status_code == 200:
            data = resp.json()
            if data and data.get("display_name"):
                return {
                    "status": "success",
                    "address": data["display_name"],
                    "latitude": lat,
                    "longitude": lng
                }
            elif data and data.get("address"):
                addr = data["address"]
                parts = [
                    addr.get("road") or addr.get("pedestrian") or addr.get("suburb"),
                    addr.get("neighbourhood") or addr.get("locality"),
                    addr.get("city") or addr.get("town") or addr.get("village") or addr.get("county"),
                    addr.get("state"),
                    addr.get("postcode")
                ]
                clean_parts = [p for p in parts if p]
                if clean_parts:
                    return {
                        "status": "success",
                        "address": ", ".join(clean_parts),
                        "latitude": lat,
                        "longitude": lng
                    }
    except Exception as e:
        logger.warning(f"Direct Nominatim reverse geocoding fallback failed: {e}")

    return {
        "status": "failed",
        "address": "Address not available — please enter manually.",
        "latitude": lat,
        "longitude": lng
    }



def call_fastapi_title_and_sentence_generation(text, title=""):
    """
    Calls MODEL 2 — Complaint Sentence / Title Model on FastAPI inference layer.
    Generates a clear concise 1-sentence issue description and 3-5 word title.
    """
    try:
        url = f"{FASTAPI_AI_URL.rstrip('/')}/api/v1/generate-title"
        resp = requests.post(url, json={"text": text, "title": title}, timeout=4)
        if resp.status_code == 200:
            data = resp.json()
            return {
                "status": "success",
                "issue_title": data.get("title", ""),
                "core_issue": data.get("core_issue", ""),
                "summary": data.get("summary", ""),
                "keywords": data.get("keywords", [])
            }
    except Exception as e:
        logger.warning(f"FastAPI Complaint Sentence Model call failed (using fallback): {e}")

    return None


def clean_location_address(raw_str, latitude=None, longitude=None):
    """
    Parses and normalizes raw address / AI / location strings to return ONLY
    a clean, human-readable address (Street, Locality, City, State).
    Strips raw AI tags, GPS coordinate strings, prefixes, and complaint keywords.
    """
    if not raw_str:
        return "Address not available"

    text = str(raw_str).strip()
    if not text:
        return "Address not available"

    # Remove known metadata prefixes
    prefixes = [
        r"Exact GPS Pin Location:\s*",
        r"GPS Location:\s*",
        r"Location provided via GPS\s*",
        r"Location:\s*",
        r"Address:\s*",
        r"AI Extracted Landmark:\s*",
        r"AI Landmark:\s*",
        r"Exact GPS Pin Location\s*",
    ]
    for p in prefixes:
        text = re.sub(p, "", text, flags=re.IGNORECASE)

    # Remove coordinate strings like "20.2961° N, 85.8245° E" or "(20.2961° N, 85.8245° E)" or "Lat 20.2961, Lng 85.8245"
    text = re.sub(r"\(?\s*[\d\.]+\s*°?\s*[NnSs]?\s*,\s*[\d\.]+\s*°?\s*[EeWw]?\s*\)?", "", text)
    text = re.sub(r"\(?\s*Lat\s*[\d\.]+\s*,\s*Lng\s*[\d\.]+\s*\)?", "", text, flags=re.IGNORECASE)

    # Remove AI metadata or issue tags in parentheses
    text = re.sub(r"\(AI Extracted Landmark:[^\)]*\)", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\(Pothole Issue[^\)]*\)", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\(Issue:[^\)]*\)", "", text, flags=re.IGNORECASE)

    # Remove leftover parentheses and brackets
    text = text.replace("(", "").replace(")", "").replace("[", "").replace("]", "")

    # Clean punctuation and whitespace
    text = re.sub(r"^[,\s\-:\.]+", "", text)
    text = re.sub(r"[,\s\-:\.]+$", "", text)
    text = re.sub(r"\s*,\s*", ", ", text)
    text = re.sub(r"\s+", " ", text).strip()

    invalid_words = {"रहता", "है", "था", "रहे", "होता", "होती", "address not provided", "not specified", "address not available", "n/a"}
    if not text or text.lower() in invalid_words:
        return "Address not available"

    return text


def run_ai_analysis_for_grievance(grievance):
    """
    Runs actual local model predictions for a grievance and saves AIAnalysis & GrievanceRelation.
    Supports multilingual complaints by normalizing text for AI processing while preserving original complaint.
    Integrated with FastAPI for Model 1 (Address) and Model 2 (Complaint Sentence).
    """
    models = get_ai_models()

    # 1. Combine original grievance text + OCR text from attachments if any
    raw_full_text = f"{grievance.title} {grievance.description}".strip()

    ocr_extracted_text = ""
    for attachment in grievance.attachments.all():
        file_path = getattr(attachment.file, "path", None)
        if file_path and os.path.exists(file_path):
            ext = os.path.splitext(file_path)[1].lower()
            if ext in [".png", ".jpg", ".jpeg"]:
                extracted = extract_ocr_text_from_attachment(file_path)
                if extracted:
                    ocr_extracted_text += " " + extracted

    if ocr_extracted_text:
        raw_full_text += " [OCR Extracted Text]: " + ocr_extracted_text

    # 2. Normalize and translate for AI processing
    norm_res = normalize_and_translate_text(raw_full_text, source_lang=getattr(grievance, "language", "en"))
    detected_lang = norm_res.get("detected_language", "en")
    processed_text = norm_res.get("processed_text", raw_full_text)

    # Save language and processed_description on Grievance without overwriting original title/description
    grievance.language = detected_lang
    grievance.processed_description = processed_text
    grievance.save(update_fields=["language", "processed_description"])

    # 3. MODEL 1 — Address / Location Model Integration via FastAPI
    addr_res = call_fastapi_address_extraction(processed_text)
    extracted_addr = addr_res.get("extracted_address", "").strip()
    
    # Filter out single-word Devanagari verbs, generic verbs, and non-location tokens
    invalid_single_words = {"रहता", "है", "था", "रहे", "होता", "होती", "area", "problem", "issue", "dark", "night", "remains", "days", "time", "order", "people"}
    if extracted_addr.lower() in invalid_single_words or (len(extracted_addr.split()) == 1 and not any(k in extracted_addr.lower() for k in ["road", "street", "sector", "nagar", "colony", "ward", "block", "marg", "chowk"])):
        extracted_addr = ""

    loc_obj = getattr(grievance, "location", None)
    if not loc_obj:
        loc_obj, _ = Location.objects.get_or_create(grievance=grievance)

    current_clean_addr = clean_location_address(loc_obj.address)
    extracted_clean_addr = clean_location_address(extracted_addr) if extracted_addr else "Address not available"

    if current_clean_addr != "Address not available":
        loc_obj.address = current_clean_addr
        loc_obj.save(update_fields=["address"])
    elif extracted_clean_addr != "Address not available":
        loc_obj.address = extracted_clean_addr
        loc_obj.save(update_fields=["address"])
    elif loc_obj.latitude is not None and loc_obj.longitude is not None:
        rev_res = reverse_geocode_coordinates(loc_obj.latitude, loc_obj.longitude)
        if rev_res.get("status") == "success" and rev_res.get("address"):
            loc_obj.address = clean_location_address(rev_res["address"])
            loc_obj.save(update_fields=["address"])
        else:
            loc_obj.address = "Address not available"
            loc_obj.save(update_fields=["address"])
    else:
        loc_obj.address = "Address not available"
        loc_obj.save(update_fields=["address"])



    # 4. MODEL 2 — Complaint Sentence / Title Model Integration via FastAPI
    nlp_results = call_fastapi_title_and_sentence_generation(processed_text, title=grievance.title)
    if not nlp_results or not nlp_results.get("issue_title"):
        nlp_results = run_nlp_complaint_understanding(processed_text, title=grievance.title, description=grievance.description)

    # 5. Department Classification (using processed_text)
    dept_tfidf = models["dept_tfidf"]
    dept_model = models["dept_model"]

    dept_vec = dept_tfidf.transform([processed_text])
    predicted_dept_name = dept_model.predict(dept_vec)[0]
    dept_confidence = 0.0
    if hasattr(dept_model, "predict_proba"):
        probas = dept_model.predict_proba(dept_vec)[0]
        dept_confidence = float(np.max(probas))

    department_obj, _ = Department.objects.get_or_create(
        name=predicted_dept_name,
        defaults={"description": f"AI classified department: {predicted_dept_name}"}
    )

    # 6. Priority Prediction (using processed_text)
    prio_tfidf = models["prio_tfidf"]
    prio_model = models["prio_model"]

    prio_vec = prio_tfidf.transform([processed_text])
    predicted_prio_raw = str(prio_model.predict(prio_vec)[0]).upper()
    valid_priorities = dict(Grievance.PRIORITY_CHOICES)
    predicted_priority = predicted_prio_raw if predicted_prio_raw in valid_priorities else "MEDIUM"

    if nlp_results and nlp_results.get("issue_title"):
        issue_title = nlp_results.get("issue_title")
        core_issue = nlp_results.get("core_issue") or f"Civic Concern — {issue_title}"
        summary = nlp_results.get("summary") or processed_text[:280]
        keywords = nlp_results.get("keywords") or extract_keywords(processed_text)
    else:
        keywords = extract_keywords(processed_text)
        issue_title = f"{predicted_dept_name} Issue"
        core_issue = grievance.title or issue_title
        summary = processed_text[:280]

    # Auto-populate grievance title if blank or generic
    if not grievance.title or grievance.title.strip().lower() in ["", "untitled", "voice complaint", "grievance", "null", "none"]:
        grievance.title = issue_title
        grievance.save(update_fields=["title"])

    # 7. Save or Update AIAnalysis record with detected_language & processed_text
    ai_analysis, created = AIAnalysis.objects.update_or_create(
        grievance=grievance,
        defaults={
            "issue_title": issue_title,
            "core_issue": core_issue,
            "summary": summary,
            "keywords": keywords,
            "department": department_obj,
            "priority": predicted_priority,
            "confidence": round(dept_confidence, 4),
            "detected_language": detected_lang,
            "processed_text": processed_text,
        }
    )

    StatusHistory.objects.create(
        grievance=grievance,
        old_status=grievance.status,
        new_status=grievance.status,
        event_type="AI_ANALYSIS_COMPLETED",
        actor_role="AI System",
        remark=f"AI Triage completed: Categorized under {department_obj.name} with {predicted_priority} priority."
    )

    # 8. Duplicate / Relation detection
    other_grievances = list(Grievance.objects.exclude(id=grievance.id))
    related_count = 0
    if other_grievances:
        other_texts = [(g.processed_description or f"{g.title} {g.description}") for g in other_grievances]
        dup_tfidf = models["dup_tfidf"]

        all_texts = [processed_text] + other_texts
        matrix = dup_tfidf.transform(all_texts)

        target_vec = matrix[0:1]
        other_vecs = matrix[1:]

        sims = cosine_similarity(target_vec, other_vecs)[0]

        for idx, other_g in enumerate(other_grievances):
            sim_score = float(sims[idx])
            is_dup = sim_score >= 0.8

            if sim_score >= 0.4:
                related_count += 1
                GrievanceRelation.objects.update_or_create(
                    grievance=grievance,
                    related_grievance=other_g,
                    defaults={
                        "similarity_score": round(sim_score, 4),
                        "is_duplicate": is_dup
                    }
                )

    StatusHistory.objects.create(
        grievance=grievance,
        old_status=grievance.status,
        new_status=grievance.status,
        event_type="DUPLICATE_CHECK_COMPLETED",
        actor_role="AI System",
        remark=f"Duplicate check completed. {related_count} related report(s) detected."
    )

    return ai_analysis


def run_nlp_complaint_understanding(text, title="", description=""):
    """
    Fallback modular interface for COMPLAINT UNDERSTANDING / NLP.
    """
    clean_text = re.sub(r"\s+", " ", text).strip()
    words = clean_text.split()

    if title and title.strip() and not title.lower().startswith(("untitled", "voice complaint", "grievance", "test")):
        issue_title = title.strip()
    else:
        first_clause = re.split(r"[.!?;\n]", clean_text)[0].strip()
        first_clause = re.sub(r"^(the|a|an|there is|there are|this is|please|kindly|i want to report|complaint regarding)\s+", "", first_clause, flags=re.IGNORECASE)
        title_words = first_clause.split()
        if len(title_words) > 8:
            issue_title = " ".join(title_words[:8]).capitalize()
        elif len(title_words) >= 3:
            issue_title = " ".join(title_words).capitalize()
        else:
            issue_title = (" ".join(words[:6]) if len(words) >= 6 else clean_text).capitalize()

    summary = clean_text[:280] + ("..." if len(clean_text) > 280 else "")
    keywords = extract_keywords(clean_text, max_keywords=6)

    return {
        "status": "fallback",
        "issue_title": issue_title,
        "core_issue": f"Civic Infrastructure Concern — {issue_title}",
        "summary": summary,
        "keywords": keywords,
        "important_entities": []
    }



def run_geographic_hotspot_analysis(location_data_list):
    """
    Modular interface for MODEL 7 — GEOGRAPHIC HOTSPOT DETECTION.
    Target directory: ai_models/geographic_hotspots/

    Accepts grievance location data list containing:
      - latitude
      - longitude
      - optionally time/date
      - optionally department/category

    When the real model file is provided by teammate, this interface automatically executes it.
    If the real model file is absent, returns a clearly identifiable 'model_not_available' state
    without generating fake hotspot predictions.
    """
    hotspot_dir = os.path.join(MODELS_DIR, "geographic_hotspots")
    if os.path.exists(hotspot_dir):
        model_files = [f for f in os.listdir(hotspot_dir) if f.endswith((".pkl", ".joblib", ".pt", ".onnx"))]
        if model_files:
            model_path = os.path.join(hotspot_dir, model_files[0])
            try:
                model = joblib.load(model_path)
                predictions = model.predict(location_data_list)
                return {
                    "status": "available",
                    "hotspots": predictions
                }
            except Exception:
                pass

    return {
        "status": "model_not_available",
        "message": "MODEL 7 (Geographic Hotspot Detection) is waiting for teammate model file.",
        "hotspots": []
    }


