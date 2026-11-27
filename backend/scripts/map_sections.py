import pymupdf
import re

doc = pymupdf.open("d:/cat/papers/2025slot1.pdf")
print("=== SECTION BREAKDOWN IN 2025slot1.pdf ===")

sections_found = []
for pno in range(len(doc)):
    txt = doc[pno].get_text("text")
    for sec in ["Section : VARC", "Section : DILR", "Section : QA"]:
        if sec in txt:
            sections_found.append((pno + 1, sec))

# Deduplicate consecutive pages
curr_sec = None
for page, sec in sections_found:
    if sec != curr_sec:
        print(f"Page {page:02d}: Starts {sec}")
        curr_sec = sec

print(f"Total Pages: {len(doc)}")
doc.close()
