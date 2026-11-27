import uuid
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import AuthenticatedUser, get_current_user
from app.models.strategy import Strategy, UserStrategy
from app.schemas.strategy import StrategyCreate, StrategyOut, UserStrategyUpdate

router = APIRouter()


@router.get("/", response_model=List[StrategyOut])
def list_strategies(
    section: Optional[str] = None,
    question_type: Optional[str] = None,
    db: Session = Depends(get_db),
    user: AuthenticatedUser = Depends(get_current_user)
):
    """
    List strategies with user's personal mastery metrics mapped.
    """
    stmt = select(Strategy)
    if section:
        stmt = stmt.filter(Strategy.section == section)
    if question_type:
        stmt = stmt.filter(Strategy.question_type == question_type)

    strategies = db.execute(stmt).scalars().all()

    # Fetch user strategy personal bookmarks & mastery
    user_stmt = select(UserStrategy).filter(UserStrategy.user_id == user.id)
    user_res = db.execute(user_stmt)
    user_strategy_map = {us.strategy_id: us for us in user_res.scalars().all()}

    output = []
    for s in strategies:
        user_meta = user_strategy_map.get(s.id)
        output.append({
            "id": s.id,
            "title": s.title,
            "section": s.section,
            "question_type": s.question_type,
            "when_to_use": s.when_to_use,
            "steps": s.steps,
            "worked_example": s.worked_example,
            "time_saving_benefit": s.time_saving_benefit,
            "limitations": s.limitations,
            "is_system_verified": s.is_system_verified,
            "mastery_level": user_meta.mastery_level if user_meta else "discovered",
            "practice_attempts": user_meta.practice_attempts if user_meta else 0,
            "successful_attempts": user_meta.successful_attempts if user_meta else 0,
            "personal_notes": user_meta.personal_notes if user_meta else None
        })
    return output


@router.post("/{strategy_id}/save")
def save_strategy_to_personal_bank(
    strategy_id: uuid.UUID,
    db: Session = Depends(get_db),
    user: AuthenticatedUser = Depends(get_current_user)
):
    """
    Saves or bookmarks a strategy to the aspirant's personal Strategy Bank.
    """
    stmt = select(UserStrategy).filter(
        UserStrategy.user_id == user.id,
        UserStrategy.strategy_id == strategy_id
    )
    existing = db.execute(stmt).scalar_one_or_none()
    if existing:
        return {"message": "Strategy already saved in your bank", "mastery_level": existing.mastery_level}

    new_user_strat = UserStrategy(
        user_id=user.id,
        strategy_id=strategy_id,
        mastery_level="discovered",
        practice_attempts=0,
        successful_attempts=0
    )
    db.add(new_user_strat)
    db.commit()
    return {"message": "Strategy saved to personal Strategy Bank", "mastery_level": "discovered"}


@router.patch("/{strategy_id}/notes")
def update_personal_strategy_notes(
    strategy_id: uuid.UUID,
    update: UserStrategyUpdate,
    db: Session = Depends(get_db),
    user: AuthenticatedUser = Depends(get_current_user)
):
    """
    Updates personal caveats, traps, and reflections on a saved strategy.
    """
    stmt = select(UserStrategy).filter(
        UserStrategy.user_id == user.id,
        UserStrategy.strategy_id == strategy_id
    )
    user_strat = db.execute(stmt).scalar_one_or_none()
    if not user_strat:
        user_strat = UserStrategy(
            user_id=user.id,
            strategy_id=strategy_id,
            mastery_level=update.mastery_level or "discovered",
            personal_notes=update.personal_notes
        )
        db.add(user_strat)
    else:
        if update.personal_notes is not None:
            user_strat.personal_notes = update.personal_notes
        if update.mastery_level is not None:
            user_strat.mastery_level = update.mastery_level

    db.commit()
    return {"message": "Personal notes updated successfully"}
