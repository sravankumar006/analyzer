import json
from app.services.document_parser.cat_ion_parser import CATIONParser

pdf_path = "d:/cat/papers/2025slot1.pdf"
print(f"Testing CATIONParser on {pdf_path}...")

parser = CATIONParser(pdf_path)
data = parser.parse_paper()
parser.close()

meta = data["metadata"]
sections = data["sections"]

print("\n" + "=" * 60)
print(f"PARSED METADATA: {meta['title']} | Year: {meta['year']} | Pages: {meta['total_pages']}")
print("=" * 60)

# 1. VARC Summary
varc_passages = sections["VARC"]["passages"]
varc_standalone = sections["VARC"]["standalone_questions"]
print(f"\n[VARC SECTION]")
print(f"Total RC Passages: {len(varc_passages)}")
for i, p in enumerate(varc_passages, 1):
    print(f"  Passage {i}: '{p['title'][:50]}...' ({p['word_count']} words, {len(p['paragraphs'])} paras, {len(p['questions'])} questions)")
    for q in p["questions"]:
        opt_count = len(q["options"]) if q["options"] else 0
        print(f"    - Q.{q['question_number']} ({q['question_type']}): {opt_count} options, prompt: '{q['prompt'][:60]}...'")

print(f"Total Standalone VA Questions: {len(varc_standalone)}")
for q in varc_standalone:
    print(f"  - Q.{q['question_number']} ({q['question_type']}): prompt: '{q['prompt'][:60]}...'")

# 2. DILR Summary
dilr_sets = sections["DILR"]["sets"]
dilr_standalone = sections["DILR"]["standalone_questions"]
print(f"\n[DILR SECTION]")
print(f"Total DILR Sets: {len(dilr_sets)}")
for i, s in enumerate(dilr_sets, 1):
    print(f"  Set {i}: {len(s['questions'])} questions, context: '{s['context_text'][:60]}...'")
print(f"Total Standalone DILR Questions: {len(dilr_standalone)}")

# 3. QA Summary
qa_questions = sections["QA"]["questions"]
print(f"\n[QA SECTION]")
print(f"Total QA Questions: {len(qa_questions)}")
print(f"  MCQ count: {sum(1 for q in qa_questions if not q['is_tita'])}, TITA count: {sum(1 for q in qa_questions if q['is_tita'])}")

print("\n" + "=" * 60)
total_extracted = sum(len(p['questions']) for p in varc_passages) + len(varc_standalone) + sum(len(s['questions']) for s in dilr_sets) + len(dilr_standalone) + len(qa_questions)
print(f"GRAND TOTAL QUESTIONS EXTRACTED: {total_extracted} (Expected: ~66 questions for CAT)")
print("=" * 60)
