import pymupdf

doc = pymupdf.open("d:/cat/papers/2025slot1.pdf")
print("=== DILR PAGE 23 PREVIEW ===")
txt = doc[22].get_text("text") # 0-indexed Page 23
lines = txt.split("\n")
print("\n".join(lines[:30]))
doc.close()
