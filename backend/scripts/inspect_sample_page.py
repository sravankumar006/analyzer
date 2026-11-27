import pymupdf

doc = pymupdf.open("d:/cat/papers/2025slot1.pdf")
print("=== PAGE 1 DETAILED TEXT ===")
print(doc[0].get_text("text"))
print("=== PAGE 2 DETAILED TEXT ===")
print(doc[1].get_text("text"))
doc.close()
