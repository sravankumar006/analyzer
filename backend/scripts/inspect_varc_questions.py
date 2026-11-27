import pymupdf
import re

doc = pymupdf.open("d:/cat/papers/2025slot1.pdf")
print("=== VARC QUESTIONS (PAGES 1 - 22) ===")

q_pattern = re.compile(r"^Q\.(\d+)", re.MULTILINE)
subq_pattern = re.compile(r"SubQuestion No\s*:\s*(\d+)", re.MULTILINE)

varc_questions = []
for pno in range(22):
    txt = doc[pno].get_text("text")
    matches = q_pattern.findall(txt)
    is_rc = "Comprehension:" in txt
    for m in matches:
        varc_questions.append((int(m), pno + 1, "RC" if is_rc else "VA"))

# Deduplicate by question number
seen = set()
unique_varc = []
for qn, page, kind in varc_questions:
    if qn not in seen:
        seen.add(qn)
        unique_varc.append((qn, page, kind))

print(f"Total Unique Questions found in VARC: {len(unique_varc)}")
for qn, page, kind in sorted(unique_varc):
    print(f"Q.{qn:02d} (Page {page:02d}) -> {kind}")

doc.close()
