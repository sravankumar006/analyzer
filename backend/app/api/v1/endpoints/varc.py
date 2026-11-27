import uuid
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.core.database import get_db
from app.core.security import AuthenticatedUser, get_current_user
from app.models.passage import RCPassage
from app.models.question import Question, AnswerKeySource
from app.models.paper import Section, ExamPaper
from app.models.explanation import AIExplanation
from app.models.session import LearningSession, LearningSessionStep
from app.schemas.varc import RCPassageOut, LearningSessionStateUpdate

router = APIRouter()


@router.get("/passages", response_model=List[RCPassageOut])
def list_rc_passages(
    db: Session = Depends(get_db),
    user: AuthenticatedUser = Depends(get_current_user)
):
    """
    Returns curated Reading Comprehension passages with paragraph structures and associated questions.
    """
    stmt = (
        select(RCPassage)
        .options(
            selectinload(RCPassage.section).selectinload(Section.paper),
            selectinload(RCPassage.questions).selectinload(Question.answer_key_sources),
            selectinload(RCPassage.questions).selectinload(Question.ai_explanations)
        )
        .order_by(RCPassage.page_start.asc().nullslast())
    )
    passages = db.execute(stmt).scalars().all()
    
    output = []
    for p_idx, p in enumerate(passages, 1):
        paper = p.section.paper if p.section else None
        paper_title = paper.title if paper else "CAT Reference"
        paper_year = paper.year if paper else 2025
        paper_slot = paper.slot if paper else "Slot 1"

        questions_out = []
        sorted_qs = sorted(p.questions, key=lambda q: q.question_number)
        for q_idx, q in enumerate(sorted_qs, 1):
            active_key = None
            is_official = False
            for k in q.answer_key_sources:
                if k.is_active_key:
                    active_key = k.correct_answer
                    is_official = (k.source_type == "official_convenor")
                    break

            five_pillars = None
            if q.ai_explanations:
                exp = q.ai_explanations[0]
                five_pillars = {
                    "recognition_trick": exp.recognition_trick,
                    "solving_strategy": exp.solving_strategy,
                    "time_saver": exp.time_saver,
                    "common_traps": exp.common_traps,
                    "strategy_limitations": exp.strategy_limitations,
                    "option_breakdowns": exp.option_breakdowns
                }

            provenance = f"{paper_title} • Passage {p_idx}, Question {q_idx} (Official Q.{q.question_number})"

            questions_out.append({
                "id": q.id,
                "question_number": q.question_number,
                "question_type": q.question_type,
                "prompt": q.prompt,
                "options": q.options,
                "is_tita": q.is_tita,
                "content_state": q.content_state,
                "active_answer_key": active_key,
                "is_answer_official": is_official,
                "exam_provenance": provenance,
                "exam_title": paper_title,
                "passage_index": p_idx,
                "sub_question_number": q_idx,
                "five_pillars": five_pillars
            })
        
        output.append({
            "id": p.id,
            "title": p.title,
            "raw_text": p.raw_text,
            "paragraphs": p.paragraphs,
            "word_count": p.word_count,
            "genre_domain": p.genre_domain,
            "content_state": p.content_state,
            "exam_title": paper_title,
            "exam_year": paper_year,
            "exam_slot": paper_slot,
            "passage_index": p_idx,
            "questions": questions_out
        })
    return output


@router.get("/passages/{passage_id}", response_model=RCPassageOut)
def get_rc_passage(
    passage_id: uuid.UUID,
    db: Session = Depends(get_db),
    user: AuthenticatedUser = Depends(get_current_user)
):
    """
    Returns a single RC passage with its detailed paragraph functions and questions.
    """
    stmt = (
        select(RCPassage)
        .filter(RCPassage.id == passage_id)
        .options(
            selectinload(RCPassage.section).selectinload(Section.paper),
            selectinload(RCPassage.questions).selectinload(Question.answer_key_sources),
            selectinload(RCPassage.questions).selectinload(Question.ai_explanations)
        )
    )
    passage = db.execute(stmt).scalar_one_or_none()
    if not passage:
        raise HTTPException(status_code=404, detail="Passage not found")

    paper = passage.section.paper if passage.section else None
    paper_title = paper.title if paper else "CAT Reference"
    paper_year = paper.year if paper else 2025
    paper_slot = paper.slot if paper else "Slot 1"

    questions_out = []
    sorted_qs = sorted(passage.questions, key=lambda q: q.question_number)
    for q_idx, q in enumerate(sorted_qs, 1):
        active_key = None
        is_official = False
        for k in q.answer_key_sources:
            if k.is_active_key:
                active_key = k.correct_answer
                is_official = (k.source_type == "official_convenor")
                break

        five_pillars = None
        if q.ai_explanations:
            exp = q.ai_explanations[0]
            five_pillars = {
                "recognition_trick": exp.recognition_trick,
                "solving_strategy": exp.solving_strategy,
                "time_saver": exp.time_saver,
                "common_traps": exp.common_traps,
                "strategy_limitations": exp.strategy_limitations,
                "option_breakdowns": exp.option_breakdowns
            }

        provenance = f"{paper_title} • Question {q_idx} (Official Q.{q.question_number})"

        questions_out.append({
            "id": q.id,
            "question_number": q.question_number,
            "question_type": q.question_type,
            "prompt": q.prompt,
            "options": q.options,
            "is_tita": q.is_tita,
            "content_state": q.content_state,
            "active_answer_key": active_key,
            "is_answer_official": is_official,
            "exam_provenance": provenance,
            "exam_title": paper_title,
            "sub_question_number": q_idx,
            "five_pillars": five_pillars
        })

    return {
        "id": passage.id,
        "title": passage.title,
        "raw_text": passage.raw_text,
        "paragraphs": passage.paragraphs,
        "word_count": passage.word_count,
        "genre_domain": passage.genre_domain,
        "content_state": passage.content_state,
        "exam_title": paper_title,
        "exam_year": paper_year,
        "exam_slot": paper_slot,
        "questions": questions_out
    }


@router.post("/sessions/{passage_id}/start")
def start_or_resume_learning_session(
    passage_id: uuid.UUID,
    db: Session = Depends(get_db),
    user: AuthenticatedUser = Depends(get_current_user)
):
    """
    Initializes or resumes a guided learning session for an RC passage (Duolingo-style progress).
    """
    stmt = (
        select(LearningSession)
        .filter(
            LearningSession.user_id == user.id,
            LearningSession.entity_id == passage_id,
            LearningSession.session_status == "in_progress"
        )
    )
    existing_session = db.execute(stmt).scalar_one_or_none()
    if existing_session:
        return {
            "session_id": existing_session.id,
            "resumed": True,
            "current_step_index": existing_session.current_step_index,
            "session_state_snapshot": existing_session.session_state_snapshot,
            "score": existing_session.score
        }

    new_session = LearningSession(
        user_id=user.id,
        module_type="rc_guided",
        entity_id=passage_id,
        session_status="in_progress",
        current_step_index=0,
        total_steps=5,
        session_state_snapshot={"active_step": "macro_reading", "highlighted_paragraphs": [1]}
    )
    db.add(new_session)
    db.commit()
    db.refresh(new_session)

    return {
        "session_id": new_session.id,
        "resumed": False,
        "current_step_index": 0,
        "session_state_snapshot": new_session.session_state_snapshot,
        "score": 0
    }


@router.post("/sessions/{session_id}/step")
def update_learning_session_step(
    session_id: uuid.UUID,
    update_data: LearningSessionStateUpdate,
    db: Session = Depends(get_db),
    user: AuthenticatedUser = Depends(get_current_user)
):
    """
    Saves step progress and checkpoints the finite state machine.
    """
    stmt = select(LearningSession).filter(
        LearningSession.id == session_id,
        LearningSession.user_id == user.id
    )
    session = db.execute(stmt).scalar_one_or_none()
    if not session:
        raise HTTPException(status_code=404, detail="Learning session not found")

    session.current_step_index = update_data.current_step_index
    session.session_state_snapshot = update_data.session_state_snapshot
    session.score += update_data.score_increment

    if update_data.current_step_index >= session.total_steps - 1:
        session.session_status = "completed"

    if update_data.step_type:
        step_log = LearningSessionStep(
            session_id=session.id,
            step_index=update_data.current_step_index,
            step_type=update_data.step_type,
            prompt_presented=f"Step {update_data.current_step_index}: {update_data.step_type}",
            user_response=update_data.user_response,
            is_correct=update_data.is_correct,
            time_spent_seconds=update_data.time_spent_seconds
        )
        db.add(step_log)

    db.commit()
    return {
        "success": True,
        "current_step_index": session.current_step_index,
        "session_status": session.session_status,
        "score": session.score
    }
