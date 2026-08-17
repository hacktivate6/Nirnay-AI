
import re
import easyocr

reader = easyocr.Reader(["en"], gpu=False)

def extract_complaint_text(image_path):
    results = reader.readtext(image_path)

    extracted_text = " ".join([result[1] for result in results])

    cleaned_text = re.sub(r"\s+", " ", extracted_text).strip()

    return cleaned_text
