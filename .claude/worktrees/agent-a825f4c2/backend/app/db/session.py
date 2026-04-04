"""
Database engine, session factory, and foundational event listeners.

Provides:
  - engine: SQLAlchemy Engine configured from settings.DATABASE_URL
  - SessionLocal: sessionmaker factory for creating DB sessions
  - get_db: FastAPI dependency for injecting a DB session per request

Event listeners:
  1. WAL mode + synchronous=NORMAL for SQLite (Pattern 1 from RESEARCH.md)
  2. Global soft-delete filter so queries never return rows with deleted_at set
     unless explicitly opted-in via execution option "include_deleted=True"
"""

from typing import Generator

from sqlalchemy import create_engine, event, text
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker, with_loader_criteria

from app.core.config import settings
from app.db.base_class import Base, SoftDeleteMixin

# ---------------------------------------------------------------------------
# Engine & Session factory
# ---------------------------------------------------------------------------

engine = create_engine(
    settings.DATABASE_URL,
    # connect_args only matters for SQLite — safe to pass for other drivers too
    connect_args={"check_same_thread": False},
)

SessionLocal = sessionmaker(
    bind=engine,
    autocommit=False,
    autoflush=False,
    expire_on_commit=False,
)


# ---------------------------------------------------------------------------
# Event listener 1: SQLite WAL mode
# ---------------------------------------------------------------------------
# Pattern 1 from RESEARCH.md — enable WAL journal mode and NORMAL sync level.
# This prevents "database is locked" errors when the app and DB Browser
# are open simultaneously.
# ---------------------------------------------------------------------------


@event.listens_for(Engine, "connect")
def set_sqlite_pragma(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA journal_mode=WAL")
    cursor.execute("PRAGMA synchronous=NORMAL")
    cursor.close()


# ---------------------------------------------------------------------------
# Event listener 2: Global soft-delete filter
# ---------------------------------------------------------------------------
# Pattern 2 from RESEARCH.md — transparently exclude soft-deleted rows from
# all SELECT queries unless the query is explicitly marked with
#   .execution_options(include_deleted=True)
# ---------------------------------------------------------------------------


def _soft_delete_criteria(cls):
    """Return the soft-delete WHERE clause for a mapped class."""
    return cls.deleted_at == None  # noqa: E711


@event.listens_for(Session, "do_orm_execute")
def _add_soft_delete_filter(execute_state):
    if execute_state.is_select and not execute_state.execution_options.get(
        "include_deleted", False
    ):
        # Apply a per-class with_loader_criteria for every mapped class that
        # inherits SoftDeleteMixin.  Using the mixin class directly as the
        # entity_or_base argument does not work in SQLAlchemy 2.0 when the
        # mixin is not itself a mapped entity.
        options = []
        for mapper in Base.registry.mappers:
            if issubclass(mapper.class_, SoftDeleteMixin):
                options.append(
                    with_loader_criteria(mapper.class_, _soft_delete_criteria)
                )
        if options:
            execute_state.statement = execute_state.statement.options(*options)


# ---------------------------------------------------------------------------
# FastAPI dependency
# ---------------------------------------------------------------------------


def get_db() -> Generator[Session, None, None]:
    """Yield a database session, closing it after the request completes."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
