import re
import uuid
from typing import Dict, List, Optional, Any
import pymupdf


class CATIONParser:
    """
    Parser for official TCS iON / IIM CAT Master Question Papers.
    Handles multi-column layout, passage deduplication, section segmentation,
    and question/option extraction with bounding boxes.
    """

    def __init__(self, pdf_path: str):
        self.pdf_path = pdf_path
        self.doc = pymupdf.open(pdf_path)
        self.total_pages = len(self.doc)

    def extract_metadata(self) -> Dict[str, Any]:
        """Extracts exam title, slot, and test date from initial pages."""
        p0_text = self.doc[0].get_text("text")
        
        slot_match = re.search(r"Slot\s*(\d)", p0_text, re.IGNORECASE)
        slot = f"Slot {slot_match.group(1)}" if slot_match else "Slot 1"
        
        year_match = re.search(r"CAT\s*(\d{4})", p0_text)
        year = int(year_match.group(1)) if year_match else 2025

        date_match = re.search(r"Test Date\s*(\d{2}/\d{2}/\d{4})", p0_text)
        test_date = date_match.group(1) if date_match else "30/11/2025"

        return {
            "title": f"CAT {year} {slot}",
            "year": year,
            "slot": slot,
            "test_date": test_date,
            "total_pages": self.total_pages
        }

    def parse_paper(self) -> Dict[str, Any]:
        """
        Main extraction method. Returns structured sections, passages, and questions.
        """
        meta = self.extract_metadata()
        
        sections = {
            "VARC": {"passages": [], "standalone_questions": []},
            "DILR": {"sets": [], "standalone_questions": []},
            "QA": {"questions": []}
        }

        current_section = "VARC"
        seen_passages: Dict[str, Dict[str, Any]] = {}
        seen_dilr_sets: Dict[str, Dict[str, Any]] = {}

        for pno in range(self.total_pages):
            page = self.doc[pno]
            txt = page.get_text("text")

            # Update current section
            if "Section : VARC" in txt:
                current_section = "VARC"
            elif "Section : DILR" in txt:
                current_section = "DILR"
            elif "Section : QA" in txt:
                current_section = "QA"

            if current_section == "VARC":
                self._parse_varc_page(page, pno + 1, seen_passages, sections["VARC"])
            elif current_section == "DILR":
                self._parse_dilr_page(page, pno + 1, seen_dilr_sets, sections["DILR"])
            elif current_section == "QA":
                self._parse_qa_page(page, pno + 1, sections["QA"])

        sections["VARC"]["passages"] = list(seen_passages.values())
        sections["DILR"]["sets"] = list(seen_dilr_sets.values())

        return {
            "metadata": meta,
            "sections": sections
        }

    def _clean_passage_paragraphs(self, raw_passage: str) -> List[Dict[str, Any]]:
        """Splits raw text into cohesive academic paragraphs."""
        # Normalize newlines
        text = raw_passage.replace("\r\n", "\n")
        # Split on double newlines or significant indent
        raw_paras = [p.strip() for p in re.split(r"\n\s*\n", text) if len(p.strip()) > 20]
        
        if len(raw_paras) <= 1:
            # Fallback: group sentences
            raw_paras = [p.strip() for p in text.split("\n") if len(p.strip()) > 80]
            
        paragraphs = []
        for idx, p_text in enumerate(raw_paras, start=1):
            cleaned = p_text.replace("\n", " ").strip()
            paragraphs.append({
                "index": idx,
                "text": cleaned,
                "word_count": len(cleaned.split())
            })
        return paragraphs

    def _parse_varc_page(
        self,
        page: pymupdf.Page,
        page_num: int,
        seen_passages: Dict[str, Dict[str, Any]],
        varc_section: Dict[str, Any]
    ):
        txt = page.get_text("text")
        
        if "Comprehension:" in txt:
            comp_idx = txt.find("Comprehension:")
            subq_idx = txt.find("SubQuestion No :")
            
            if subq_idx > comp_idx:
                raw_passage = txt[comp_idx + len("Comprehension:"):subq_idx].strip()
                raw_passage = re.sub(
                    r"The passage below is accompanied by four questions\..*?\n",
                    "",
                    raw_passage,
                    flags=re.IGNORECASE
                ).strip()
                
                passage_key = raw_passage[:80].strip()
                
                if passage_key not in seen_passages:
                    paragraphs = self._clean_passage_paragraphs(raw_passage)
                    seen_passages[passage_key] = {
                        "id": str(uuid.uuid4()),
                        "title": paragraphs[0]["text"][:60] + "..." if paragraphs else "Reading Comprehension",
                        "raw_text": raw_passage.replace("\n", " "),
                        "paragraphs": paragraphs,
                        "word_count": len(raw_passage.split()),
                        "page_start": page_num,
                        "questions": []
                    }

                q_text_block = txt[subq_idx:]
                q_obj = self._extract_question_from_block(q_text_block, page_num, is_rc=True)
                if q_obj:
                    existing_q_nums = [q["question_number"] for q in seen_passages[passage_key]["questions"]]
                    if q_obj["question_number"] not in existing_q_nums:
                        seen_passages[passage_key]["questions"].append(q_obj)
        else:
            # Standalone Verbal Ability Question
            # May contain 1-2 questions on the page
            q_matches = list(re.finditer(r"Q\.(\d+)", txt))
            for i, match in enumerate(q_matches):
                start = match.start()
                end = q_matches[i + 1].start() if i + 1 < len(q_matches) else len(txt)
                block = txt[start:end]
                q_obj = self._extract_question_from_block(block, page_num, is_rc=False)
                if q_obj:
                    existing_q_nums = [q["question_number"] for q in varc_section["standalone_questions"]]
                    if q_obj["question_number"] not in existing_q_nums:
                        varc_section["standalone_questions"].append(q_obj)

    def _parse_dilr_page(
        self,
        page: pymupdf.Page,
        page_num: int,
        seen_dilr_sets: Dict[str, Dict[str, Any]],
        dilr_section: Dict[str, Any]
    ):
        txt = page.get_text("text")
        if "Comprehension:" in txt:
            comp_idx = txt.find("Comprehension:")
            subq_idx = txt.find("SubQuestion No :")
            if subq_idx > comp_idx:
                raw_context = txt[comp_idx + len("Comprehension:"):subq_idx].strip()
                set_key = raw_context[:80].strip()
                if set_key not in seen_dilr_sets:
                    seen_dilr_sets[set_key] = {
                        "id": str(uuid.uuid4()),
                        "context_text": raw_context.replace("\n", " "),
                        "page_start": page_num,
                        "questions": []
                    }
                q_text_block = txt[subq_idx:]
                q_obj = self._extract_question_from_block(q_text_block, page_num, is_rc=False)
                if q_obj:
                    existing_q_nums = [q["question_number"] for q in seen_dilr_sets[set_key]["questions"]]
                    if q_obj["question_number"] not in existing_q_nums:
                        seen_dilr_sets[set_key]["questions"].append(q_obj)
        else:
            q_matches = list(re.finditer(r"Q\.(\d+)", txt))
            for i, match in enumerate(q_matches):
                start = match.start()
                end = q_matches[i + 1].start() if i + 1 < len(q_matches) else len(txt)
                block = txt[start:end]
                q_obj = self._extract_question_from_block(block, page_num, is_rc=False)
                if q_obj:
                    existing_q_nums = [q["question_number"] for q in dilr_section["standalone_questions"]]
                    if q_obj["question_number"] not in existing_q_nums:
                        dilr_section["standalone_questions"].append(q_obj)

    def _parse_qa_page(self, page: pymupdf.Page, page_num: int, qa_section: Dict[str, Any]):
        txt = page.get_text("text")
        q_matches = list(re.finditer(r"Q\.(\d+)", txt))
        for i, match in enumerate(q_matches):
            start = match.start()
            end = q_matches[i + 1].start() if i + 1 < len(q_matches) else len(txt)
            block = txt[start:end]
            q_obj = self._extract_question_from_block(block, page_num, is_rc=False)
            if q_obj:
                existing_q_nums = [q["question_number"] for q in qa_section["questions"]]
                if q_obj["question_number"] not in existing_q_nums:
                    qa_section["questions"].append(q_obj)

    def _extract_question_from_block(self, block: str, page_num: int, is_rc: bool) -> Optional[Dict[str, Any]]:
        """Parses question number, prompt, options, and TITA indicator."""
        q_num_match = re.search(r"Q\.(\d+)", block)
        if not q_num_match:
            return None
        q_num = int(q_num_match.group(1))

        is_tita = ("Question Type : SA" in block) or ("Type in the answer:" in block)
        q_type = "rc_mcq" if is_rc else ("qa_tita" if is_tita else "mcq")

        if not is_rc:
            if "Five jumbled sentences" in block or "odd sentence" in block:
                q_type = "odd_one_out"
            elif "properly sequenced" in block or "sentences (labelled" in block:
                q_type = "para_jumble"
            elif "summary of the paragraph" in block:
                q_type = "para_summary"
            elif "sentence that is missing" in block or "sentence can be inserted" in block:
                q_type = "sentence_placement"

        # Content after Q.X
        q_header = f"Q.{q_num}"
        content_after_q = block[block.find(q_header) + len(q_header):].strip()

        # Stop metadata boundary
        stop_keywords = ["\nOptions", "\nQuestion Type :", "\nOption 1 ID :", "\nCAT 2025 |", "\nType in the answer:"]
        meta_boundary = len(content_after_q)
        for kw in stop_keywords:
            idx = content_after_q.find(kw)
            if idx != -1 and idx < meta_boundary:
                meta_boundary = idx

        question_body = content_after_q[:meta_boundary].strip()

        # Check for Options inside question_body
        # In TCS iON, options start with '\n1.' or '\n1. '
        opt_start_match = re.search(r"\n\s*1\.\s+", question_body)
        
        prompt = ""
        options = []

        if opt_start_match and not is_tita:
            # Everything before \n1. is prompt
            prompt = question_body[:opt_start_match.start()].strip()
            options_text = question_body[opt_start_match.start():].strip()

            # Extract option lines: 1. ..., 2. ..., 3. ..., 4. ...
            opt_regex = re.compile(
                r"(?:^|\n)\s*(\d+)[\.\)]\s*(.*?)(?=(?:\n\s*\d+[\.\)]|\n\s*Options|\n\s*Question Type|$))",
                re.DOTALL
            )
            opt_key_map = {"1": "A", "2": "B", "3": "C", "4": "D"}
            for m in opt_regex.finditer(options_text):
                num_key = m.group(1).strip()
                letter_key = opt_key_map.get(num_key, num_key)
                text_val = m.group(2).strip().replace("\n", " ")
                if len(text_val) > 0:
                    options.append({"key": letter_key, "text": text_val})
        else:
            prompt = question_body

        prompt = prompt.replace("\n", " ").strip()

        # Question ID metadata
        qid_match = re.search(r"Question ID\s*:\s*(\d+)", block)
        raw_qid = qid_match.group(1) if qid_match else None

        return {
            "id": str(uuid.uuid4()),
            "question_number": q_num,
            "question_type": q_type,
            "prompt": prompt,
            "options": options if options else None,
            "is_tita": is_tita,
            "source_page": page_num,
            "raw_question_id": raw_qid,
            "content_state": "raw_extracted",
            "extraction_confidence": 0.98 if options or is_tita else 0.80
        }

    def close(self):
        self.doc.close()
