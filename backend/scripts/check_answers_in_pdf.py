import pymupdf

doc = pymupdf.open("d:/cat/papers/2025slot1.pdf")
print("=== SEARCHING FOR ANSWER MARKS IN 2025slot1.pdf ===")
candidates = ["Chosen Option", "Correct", "Key", "Answer", "Status", "Marked"]
found_samples = []

for pno in range(len(doc)):
    txt = doc[pno].get_text("text")
    for c in ["Chosen Option", "Status :", "Correct Option", "Given Answer"]:
        if c in txt:
            found_samples.append((pno, c))

print(f"Total matching markers found across {len(doc)} pages: {len(found_samples)}")
if found_samples:
    print(f"First 5 matches: {found_samples[:5]}")
    sample_page = found_samples[0][0]
    print(f"--- Sample text around match on Page {sample_page} ---")
    print(doc[sample_page].get_text("text")[-400:])
else:
    print("No 'Chosen Option' / 'Status' text found. This is a master question paper without candidate response watermark.")
doc.close()
