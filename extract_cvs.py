import pdfplumber
import pytesseract
from pdf2image import convert_from_path
import pandas as pd
import re
import os

# OPTIONAL: Set tesseract path on Windows
# pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

CV_FOLDER = "cvs"

email_pattern = r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+"
phone_pattern = r"(\+?\d{1,3}[\s\-]?)?\(?\d{2,4}\)?[\s\-]?\d{3,4}[\s\-]?\d{3,4}"

def extract_name(text):
    lines = [line.strip() for line in text.split("\n") if line.strip()]
    top_lines = lines[:12]

    for line in top_lines:
        if re.search(email_pattern, line):
            continue
        if re.search(r"\d", line):
            continue
        if len(line.split()) < 2 or len(line.split()) > 4:
            continue
        if not re.match(r"^[A-Za-z\s]+$", line):
            continue

        return line.title()

    return None

def extract_text_from_pdf(path):
    # Try normal text extraction first
    with pdfplumber.open(path) as pdf:
        text = "\n".join(
            page.extract_text() or "" for page in pdf.pages
        )

    # If text is too short, assume flattened → OCR
    if len(text.strip()) < 50:
        images = convert_from_path(path, dpi=300)
        text = ""
        for img in images:
            text += pytesseract.image_to_string(img, lang="eng")

    return text

results = []

for file in os.listdir(CV_FOLDER):
    if file.lower().endswith(".pdf"):
        path = os.path.join(CV_FOLDER, file)

        text = extract_text_from_pdf(path)

        email_match = re.search(email_pattern, text)
        phone_match = re.search(phone_pattern, text)

        results.append({
            "name": extract_name(text),
            "email": email_match.group(0) if email_match else None,
            "phone": phone_match.group(0) if phone_match else None
        })

df = pd.DataFrame(results)
df.to_excel("extracted_cv_contacts.xlsx", index=False)

print("Extraction complete for BOTH flattened and unflattened PDFs.")
