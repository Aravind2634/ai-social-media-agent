import os
from pathlib import Path
from typing import Generator

from dotenv import load_dotenv
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.engine import URL, make_url
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import BACKEND_ROOT

# The engine is created on import, before the application's lifespan starts.
load_dotenv(BACKEND_ROOT / ".env", override=False)
DATABASE_PATH = Path(os.environ.get("DATABASE_PATH") or BACKEND_ROOT / "company_data.db")
configured_url = (os.getenv("DATABASE_URL") or "").strip()
if configured_url:
    DATABASE_URL = make_url(configured_url)
    if DATABASE_URL.drivername not in {"mysql", "mysql+pymysql"}:
        raise ValueError("DATABASE_URL must be a mysql:// or mysql+pymysql:// URL.")
    DATABASE_URL = DATABASE_URL.set(drivername="mysql+pymysql").update_query_dict(
        {"charset": DATABASE_URL.query.get("charset", "utf8mb4")}
    )
    engine = create_engine(DATABASE_URL, pool_pre_ping=True, pool_recycle=1800)
else:
    DATABASE_URL = URL.create("sqlite", database=str(DATABASE_PATH))
    engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


class Base(DeclarativeBase):
    pass


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    from app.database.models import Company, Post  # register model metadata

    is_sqlite = engine.dialect.name == "sqlite"
    if is_sqlite:
        DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    Base.metadata.create_all(bind=engine)
    if not is_sqlite:
        return
    # Keep existing SQLite workspaces intact while adding the logo metadata to
    # databases created before company branding was introduced.
    migrations = {
        "companies": {
            "logo_path": "VARCHAR(2048)",
            "logo_status": "VARCHAR(24) NOT NULL DEFAULT 'pending'",
            "logo_error": "TEXT",
            "logo_source_url": "VARCHAR(2048)",
            "problems_solved": "JSON NOT NULL DEFAULT '[]'",
            "process": "JSON NOT NULL DEFAULT '[]'",
        },
        "posts": {
            "logo_applied": "BOOLEAN NOT NULL DEFAULT 0",
            "logo_waived": "BOOLEAN NOT NULL DEFAULT 0",
        },
    }
    with engine.begin() as connection:
        for table, columns in migrations.items():
            existing = {column["name"] for column in inspect(connection).get_columns(table)}
            for name, definition in columns.items():
                if name not in existing:
                    connection.execute(text(f'ALTER TABLE "{table}" ADD COLUMN "{name}" {definition}'))
