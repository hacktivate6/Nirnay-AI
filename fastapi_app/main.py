import os
import re
import logging
from typing import List, Optional
from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("ml_api")

app = FastAPI(
    title="NIRNAY AI — ML Inference API",
    description="FastAPI Inference layer for Address/Location Extraction and Complaint Sentence/Title Generation",
    version="1.0.0"
)

# Enable CORS for local integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global variables for models
nlp = None
kw_model = None
tokenizer = None
model = None
device = "cpu"

def load_all_models():
    """Loads spaCy, KeyBERT, and FLAN-T5 into memory with explicit status logging."""
    global nlp, kw_model, tokenizer, model, device
    
    try:
        import torch
        device = "cuda" if torch.cuda.is_available() else "cpu"
    except Exception:
        device = "cpu"
        
    logger.info(f"--- NIRNAY AI Microservice: Loading ML models on device: {device} ---")
    
    # 1. Address / Location Model (spaCy NER)
    try:
        import spacy
        try:
            nlp = spacy.load("en_core_web_sm")
        except Exception:
            logger.info("Downloading spaCy model 'en_core_web_sm'...")
            from spacy.cli import download
            download("en_core_web_sm")
            nlp = spacy.load("en_core_web_sm")
        print("Address model (spaCy): LOADED")
        logger.info("Address model (spaCy): LOADED")
    except Exception as e:
        print(f"Address model (spaCy): FAILED\nReason: {e}")
        logger.error(f"Address model (spaCy): FAILED | Reason: {e}")
        nlp = None

    # 2. KeyBERT Keyword Extractor
    try:
        from keybert import KeyBERT
        kw_model = KeyBERT()
        logger.info("KeyBERT Keyword Extractor: LOADED")
    except Exception as e:
        logger.warning(f"KeyBERT Keyword Extractor: FAILED | Reason: {e}")
        kw_model = None

    # 3. Complaint Sentence / Title Model (FLAN-T5)
    try:
        import torch
        from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
        model_name = "google/flan-t5-base"
        tokenizer = AutoTokenizer.from_pretrained(model_name)
        model = AutoModelForSeq2SeqLM.from_pretrained(model_name).to(device)
        print("Complaint sentence model (FLAN-T5): LOADED")
        logger.info("Complaint sentence model (FLAN-T5): LOADED")
    except Exception as e:
        print(f"Complaint sentence model (FLAN-T5): FAILED\nReason: {e}")
        logger.error(f"Complaint sentence model (FLAN-T5): FAILED | Reason: {e}")
        tokenizer = None
        model = None


import threading

@app.on_event("startup")
def startup_event():
    threading.Thread(target=load_all_models, daemon=True).start()



# Request / Response Schemas
class AddressRequest(BaseModel):
    text: str = Field(..., description="Complaint text or location info")
    provided_address: Optional[str] = Field(None, description="Existing user-provided address if any")

class AddressResponse(BaseModel):
    extracted_address: str
    entities: List[str]
    confidence: float
    status: str

class ReverseGeocodeRequest(BaseModel):
    latitude: float = Field(..., description="Latitude coordinate")
    longitude: float = Field(..., description="Longitude coordinate")

class ReverseGeocodeResponse(BaseModel):
    address: str
    latitude: float
    longitude: float
    status: str


class ComplaintSentenceRequest(BaseModel):
    text: str = Field(..., description="Original citizen long complaint description")
    title: Optional[str] = Field(None, description="Optional existing title")

class ComplaintSentenceResponse(BaseModel):
    summary: str = Field(..., description="Clear concise 1-sentence issue representation")
    title: str = Field(..., description="Concise 3 to 5 word title")
    core_issue: str = Field(..., description="Primary core issue")
    keywords: List[str]
    status: str

class FullAnalysisRequest(BaseModel):
    text: str = Field(..., description="Full complaint text")

class FullAnalysisResponse(BaseModel):
    title: str
    core_issue: str
    summary: str
    keywords: List[str]
    entities: List[str]
    extracted_address: str
    status: str


def generate_llm_text(prompt: str, text: str) -> str:
    """Helper to generate text using FLAN-T5 if loaded, else fallback to extraction."""
    if tokenizer and model:
        try:
            import torch
            query = f"{prompt}: {text}"
            inputs = tokenizer(query, return_tensors="pt", max_length=512, truncation=True).to(device)
            with torch.no_grad():
                outputs = model.generate(**inputs, max_new_tokens=40)
            result = tokenizer.decode(outputs[0], skip_special_tokens=True).strip()
            if result:
                return result
        except Exception as e:
            logger.warning(f"FLAN-T5 generation error: {e}")

    # Pure Python Rule-Based Fallback if FLAN-T5 is loading or unavailable
    clean_text = re.sub(r"\s+", " ", text).strip()
    sentences = [s.strip() for s in re.split(r"[.!?\n]", clean_text) if s.strip()]
    if prompt.startswith("Write a concise 3 to 5 word title"):
        words = clean_text.split()
        return " ".join(words[:5]).capitalize() if words else "Grievance Report"
    elif prompt.startswith("What is the primary core issue"):
        return sentences[0] if sentences else clean_text[:100]
    else: # Summarize sentence
        return sentences[0] if sentences else clean_text[:150]


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "device": device,
        "models_loaded": {
            "spacy": nlp is not None,
            "keybert": kw_model is not None,
            "flan_t5": model is not None
        }
    }


@app.post("/api/v1/extract-address", response_model=AddressResponse)
def extract_address(request: AddressRequest):
    text = request.text.strip()
    if not text:
        return AddressResponse(
            extracted_address="",
            entities=[],
            confidence=0.0,
            status="empty_input"
        )
        
    extracted_entities = []
    address_parts = []
    
    # Filter out single-word Devanagari words, generic verbs, and non-location tokens
    invalid_words = {"रहता", "है", "था", "रहे", "होता", "होती", "area", "problem", "issue", "dark", "night", "remains", "days", "time", "order", "people"}

    if nlp:
        try:
            doc = nlp(text)
            for ent in doc.ents:
                ent_clean = ent.text.strip()
                if ent.label_ in ["GPE", "LOC", "FAC", "ORG"]:
                    if ent_clean.lower() not in invalid_words and not re.search(r"[\u0900-\u0D7F]", ent_clean):
                        extracted_entities.append(ent_clean)
                        if ent_clean.lower() not in [p.lower() for p in address_parts]:
                            address_parts.append(ent_clean)
        except Exception as e:
            logger.error(f"Error during spaCy NER extraction: {e}")
            
    # Fallback pattern matching for common address keywords if spaCy found nothing
    if not address_parts:
        matches = re.findall(r"\b(near|at|opposite|behind|block|sector|colony|nagar|road|street|ward|village|district|panchayat|chowk)\s+([A-Za-z0-9\s,-]+)", text, flags=re.IGNORECASE)
        for m in matches:
            phrase = f"{m[0]} {m[1]}".strip()
            words = phrase.split()[:6]
            phrase_clean = " ".join(words)
            if phrase_clean.lower() not in invalid_words:
                address_parts.append(phrase_clean)

    # Reject candidate if it is a single generic word without address keywords
    candidate_address = ", ".join(address_parts) if address_parts else ""
    if candidate_address.lower() in invalid_words or (len(candidate_address.split()) == 1 and not any(k in candidate_address.lower() for k in ["road", "street", "sector", "nagar", "colony", "ward", "block", "marg", "chowk"])):
        candidate_address = ""

    confidence = 0.85 if candidate_address else 0.0

    return AddressResponse(
        extracted_address=candidate_address,
        entities=list(set(extracted_entities)),
        confidence=confidence,
        status="success"
    )


@app.post("/api/v1/reverse-geocode", response_model=ReverseGeocodeResponse)
def reverse_geocode_endpoint(request: ReverseGeocodeRequest):
    lat = request.latitude
    lng = request.longitude
    address = ""
    status_str = "failed"

    try:
        import requests
        url = f"https://nominatim.openstreetmap.org/reverse?format=jsonv2&lat={lat}&lon={lng}"
        headers = {"User-Agent": "GrievanceAI-App/1.0", "Accept-Language": "en"}
        resp = requests.get(url, headers=headers, timeout=8)
        if resp.status_code == 200:
            data = resp.json()
            if data and data.get("display_name"):
                address = data["display_name"]
                status_str = "success"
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
                    address = ", ".join(clean_parts)
                    status_str = "success"
    except Exception as e:
        logger.warning(f"Reverse geocoding error in FastAPI: {e}")

    return ReverseGeocodeResponse(
        address=address,
        latitude=lat,
        longitude=lng,
        status=status_str
    )



@app.post("/api/v1/generate-title", response_model=ComplaintSentenceResponse)
def generate_title(request: ComplaintSentenceRequest):
    text = request.text.strip()
    if not text:
        raise HTTPException(status_code=400, detail="Complaint text cannot be empty.")

    # 1. Keywords via KeyBERT or regex fallback
    keywords = []
    if kw_model:
        try:
            extracted_kw = kw_model.extract_keywords(text, top_n=5)
            keywords = [kw[0] for kw in extracted_kw]
        except Exception as e:
            logger.warning(f"KeyBERT extraction warning: {e}")
            
    if not keywords:
        stopwords = {"the", "and", "is", "in", "to", "of", "for", "with", "a", "an", "at", "by", "from", "this", "that", "issue", "problem", "complaint"}
        words = [w.lower() for w in re.findall(r"\b[a-zA-Z]{4,}\b", text) if w.lower() not in stopwords]
        freq = {}
        for w in words:
            freq[w] = freq.get(w, 0) + 1
        keywords = sorted(freq.keys(), key=lambda k: freq[k], reverse=True)[:5]

    # 2. Summary Sentence
    summary = generate_llm_text("Summarize the problem in one single clear sentence", text)
    
    # 3. 3-5 Word Title
    title = generate_llm_text("Write a concise 3 to 5 word title for this complaint", text)
    
    # 4. Core Issue
    core_issue = generate_llm_text("What is the primary core issue or defect described?", text)

    return ComplaintSentenceResponse(
        summary=summary,
        title=title,
        core_issue=core_issue,
        keywords=keywords,
        status="success"
    )


@app.post("/analyze-complaint", response_model=FullAnalysisResponse)
def analyze_complaint(request: FullAnalysisRequest):
    """Combined endpoint for compatibility with legacy ml_api.py."""
    text = request.text.strip()
    if not text:
        raise HTTPException(status_code=400, detail="Complaint text cannot be empty.")

    # Address extraction
    addr_res = extract_address(AddressRequest(text=text))
    
    # Title & sentence generation
    title_res = generate_title(ComplaintSentenceRequest(text=text))

    return FullAnalysisResponse(
        title=title_res.title,
        core_issue=title_res.core_issue,
        summary=title_res.summary,
        keywords=title_res.keywords,
        entities=addr_res.entities,
        extracted_address=addr_res.extracted_address,
        status="success"
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8001, reload=True)
