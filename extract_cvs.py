import pdfplumber
import pytesseract
from pdf2image import convert_from_path
import pandas as pd
import re
import os

# Uncomment if Tesseract is not in PATH
# pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

CV_FOLDER = "cvs"

email_pattern = r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+"
phone_pattern = r"(\+?\d{1,3}[\s\-]?)?\(?\d{2,4}\)?[\s\-]?\d{3,4}[\s\-]?\d{3,4}"

def extract_name(text):
    lines = [line.strip() for line in text.split("\n") if line.strip()]
    for line in lines[:12]:
        if re.search(email_pattern, line): continue
        if re.search(r"\d", line): continue
        if not re.match(r"^[A-Za-z\s]+$", line): continue
        if not 2 <= len(line.split()) <= 4: continue
        return line.title()
    return None

def extract_text_from_pdf(path):
    with pdfplumber.open(path) as pdf:
        text = "\n".join(page.extract_text() or "" for page in pdf.pages)

    if len(text.strip()) < 50:
        images = convert_from_path(path, dpi=300)
        text = "".join(pytesseract.image_to_string(img) for img in images)

    return text

rows = []

for file in os.listdir(CV_FOLDER):
    if file.lower().endswith(".pdf"):
        text = extract_text_from_pdf(os.path.join(CV_FOLDER, file))
        email = re.search(email_pattern, text)
        phone = re.search(phone_pattern, text)

        rows.append({
            "name": extract_name(text),
            "email": email.group(0) if email else None,
            "phone": phone.group(0) if phone else None
        })

pd.DataFrame(rows).to_excel("extracted_cv_contacts.xlsx", index=False)

print("Done. Output saved as extracted_cv_contacts.xlsx")
