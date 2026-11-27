from app.core.config import settings
from sqlalchemy import create_engine, text

eng = create_engine(settings.DATABASE_URL)
with eng.connect() as conn:
    res = conn.execute(text("SELECT table_name FROM information_schema.tables WHERE table_schema='public' ORDER BY table_name"))
    tables = [r[0] for r in res]
    print(f"SUPABASE PUBLIC TABLES COUNT: {len(tables)}")
    print(f"TABLES: {tables}")
