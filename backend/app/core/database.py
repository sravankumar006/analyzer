from typing import Generator
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, Session
from app.core.config import settings

# Determine database driver
db_url = settings.DATABASE_URL
# Strip async driver prefix if present for sqlite
if db_url.startswith("sqlite+aiosqlite://"):
    db_url = db_url.replace("sqlite+aiosqlite://", "sqlite://")

connect_args = {}
if "sqlite" in db_url:
    connect_args["check_same_thread"] = False

engine = create_engine(
    db_url,
    echo=settings.DEBUG and settings.ENVIRONMENT == "development",
    connect_args=connect_args
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


def get_db() -> Generator[Session, None, None]:
    """
    Standard database session dependency.
    FastAPI executes synchronous `def` endpoints in a dedicated threadpool,
    guaranteeing non-blocking execution.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_db_with_rls_context(user_id: str) -> Generator[Session, None, None]:
    """
    Non-bypassing RLS session dependency:
    Injects user claims into PostgreSQL session before queries execute.
    """
    db = SessionLocal()
    try:
        if "postgresql" in settings.DATABASE_URL:
            db.execute(
                text("SET LOCAL request.jwt.claim.sub = :user_id"),
                {"user_id": str(user_id)}
            )
            db.execute(text("SET LOCAL role = 'authenticated'"))
        yield db
    finally:
        db.close()
