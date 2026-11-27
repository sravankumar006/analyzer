import pymupdf

doc = pymupdf.open("d:/cat/papers/2025slot1.pdf")
print("=== PAGE 3 PREVIEW ===")
txt = doc[2].get_text("text")
lines = txt.split("\n")
print("\n".join(lines[:10]))
print("...")
print("\n".join(lines[-25:]))
doc.close()
