from typing import Optional, List, Dict, Any
from uuid import UUID
from pydantic import BaseModel, Field


class CitationVerification(BaseModel):
    paragraph_index: int
    sentence: str
    verified_in_source: bool = False


class TrapAnalysis(BaseModel):
    trap_type: str # 'Distortion', 'Out of Scope', 'Opposite/Reversed', 'Extreme Wording', 'True but Irrelevant'
    description: str
    eliminated_option: str # 'A', 'B', 'C', or 'D'


class AIExplanationGenerateRequest(BaseModel):
    question_id: UUID
    include_reusable_strategy_check: bool = True


class AIExplanationOut(BaseModel):
    id: UUID
    question_id: UUID
    derived_answer: str
    is_answer_official: bool

    # The Five Mandated Pillars
    recognition_trick: str
    solving_strategy: str
    time_saver: str
    common_traps: List[Dict[str, Any]]
    strategy_limitations: str

    # Grounding & Provenance
    passage_citations: List[Dict[str, Any]]
    evidence_grounding_score: float
    option_breakdowns: Dict[str, Any]
    model_identifier: str
    prompt_template_version: str

    class Config:
        from_attributes = True
