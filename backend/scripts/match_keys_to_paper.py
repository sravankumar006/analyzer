import re
import pymupdf
from difflib import SequenceMatcher

def similar(a, b):
    return SequenceMatcher(None, a.lower(), b.lower()).ratio()

def main():
    # 1. Parse Answer Key PDF
    key_doc = pymupdf.open("d:/cat/papers/Actual-CAT-2025-Slot-I-(Answer-Keys).pdf")
    
    # Table on Page 2
    table_text = key_doc[1].get_text("text")
    # Pattern to extract Q. No and Key
    # Format has lines like: 1. \n 4 \n 25. \n 2 \n 47. \n 4
    # Let's extract all numbers followed by keys
    table_matches = re.findall(r"(\d+)\.\s*\n([^\n]+)", table_text)
    answer_keys = {}
    for q_no_str, key_val in table_matches:
        q_no = int(q_no_str)
        if 1 <= q_no <= 68:
            answer_keys[q_no] = key_val.strip()
            
    print(f"Extracted {len(answer_keys)} answer keys from table.")

    # Explanations from Page 3 to end
    full_exp_text = ""
    for p in range(2, len(key_doc)):
        full_exp_text += key_doc[p].get_text("text") + "\n"

    # Split explanations by regex: \n(\d+)\.\s*\n
    exp_split = re.split(r"\n(?=(\d+)\.\s*\n)", full_exp_text)
    explanations = {}
    
    current_q = None
    for chunk in exp_split:
        if not chunk: continue
        match = re.match(r"^(\d+)\.\s*\n", chunk)
        if match:
            current_q = int(match.group(1))
            explanations[current_q] = chunk[match.end():].strip()

    print(f"Extracted {len(explanations)} explanations.")

    # 2. Parse 2025slot1.pdf questions
    paper_doc = pymupdf.open("d:/cat/papers/2025slot1.pdf")
    paper_questions = []
    
    cur_sec = "VARC"
    for pno, page in enumerate(paper_doc):
        ptxt = page.get_text("text")
        if "Section : VARC" in ptxt: cur_sec = "VARC"
        elif "Section : DILR" in ptxt: cur_sec = "DILR"
        elif "Section : QA" in ptxt: cur_sec = "QA"

        # Find questions
        q_matches = list(re.finditer(r"Q\.(\d+)", ptxt))
        for i, m in enumerate(q_matches):
            start = m.start()
            end = q_matches[i+1].start() if i + 1 < len(q_matches) else len(ptxt)
            block = ptxt[start:end]
            
            q_num = int(m.group(1))
            # Get body text (ignoring metadata lines)
            lines = [l.strip() for l in block.split("\n") if l.strip()]
            filtered_lines = [l for l in lines if not any(k in l for k in ["Question Type", "Question ID", "Option", "CAT 2025"])]
            content_sample = " ".join(filtered_lines[:15])

            paper_questions.append({
                "page": pno + 1,
                "section": cur_sec,
                "q_num": q_num,
                "full_block": block,
                "sample_text": content_sample
            })

    print(f"Extracted {len(paper_questions)} question occurrences from 2025slot1.pdf.")

    # 3. Match Explanations to Questions
    # For each explanation, search for keywords in paper_questions
    matches = []
    unmatched_explanations = []

    for k_num in range(1, 69):
        exp = explanations.get(k_num, "")
        key = answer_keys.get(k_num, "N/A")
        
        # Extract prominent words from explanation (ignoring generic words)
        words = re.findall(r"\b[A-Z][a-z]{3,}\b|\b[a-z]{5,}\b", exp)
        stop_words = {"option", "correct", "incorrect", "passage", "sentence", "paragraph", "author", "statement", "therefore", "however", "because", "states", "between", "answers", "given", "value", "total", "number", "follow", "following", "which"}
        keywords = [w for w in words if w.lower() not in stop_words]
        
        best_q = None
        best_score = 0
        
        for pq in paper_questions:
            score = 0
            block_lower = pq["full_block"].lower()
            for kw in keywords[:20]:
                if kw.lower() in block_lower:
                    score += 1
            if score > best_score:
                best_score = score
                best_q = pq

        if best_q and best_score >= 2:
            matches.append({
                "key_q_num": k_num,
                "key_val": key,
                "paper_sec": best_q["section"],
                "paper_q_num": best_q["q_num"],
                "paper_page": best_q["page"],
                "score": best_score,
                "exp_snippet": exp[:120].replace("\n", " "),
                "paper_snippet": best_q["sample_text"][:120]
            })
        else:
            unmatched_explanations.append(k_num)

    print(f"\nSuccessfully matched {len(matches)} of 68 questions!")
    print(f"Unmatched count: {len(unmatched_explanations)}")

    # Print matching summary by section
    print("\nSample Matched Questions Across Sections:")
    for m in matches[:15]:
        print(f"  AnswerKey Q.{m['key_q_num']} (Key: {m['key_val']}) -> Paper [{m['paper_sec']} Q.{m['paper_q_num']} on p.{m['paper_page']}]")
        print(f"     Key Exp: {m['exp_snippet']}...")
        print(f"     Paper Q: {m['paper_snippet']}...")

if __name__ == "__main__":
    main()
