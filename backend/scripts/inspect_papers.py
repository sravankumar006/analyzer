import os
import fitz # PyMuPDF

PAPERS_DIR = "d:/cat/papers"
files = [f for f in os.listdir(PAPERS_DIR) if f.endswith(".pdf")]

print(f"Found {len(files)} PDF papers in {PAPERS_DIR}:")
for fname in sorted(files):
    fpath = os.path.join(PAPERS_DIR, fname)
    doc = fitz.open(fpath)
    page_count = len(doc)
    p0_text = doc[0].get_text("text").strip()
    p_last_text = doc[-1].get_text("text").strip()
    has_text = len(p0_text) > 100
    
    print("=" * 60)
    print(f"File: {fname} | Pages: {page_count} | Digital Text: {has_text} (Page 0 length: {len(p0_text)})")
    print("--- Page 1 Preview (First 300 chars) ---")
    print(p0_text[:300].replace("\n", " "))
    print("--- Last Page Preview (First 300 chars) ---")
    print(p_last_text[:300].replace("\n", " "))
    doc.close()
