from sqlalchemy import create_engine, inspect, text
from sqlalchemy.engine import Engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from .config import DB_PATH

SQLALCHEMY_DATABASE_URL = f"sqlite:///{DB_PATH.as_posix()}"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    pass


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def _sqlite_default_sql(col) -> str | None:
    if col.default is not None and not callable(col.default.arg):
        val = col.default.arg
        if isinstance(val, bool):
            return "1" if val else "0"
        if isinstance(val, (int, float)):
            return str(val)
        if isinstance(val, str):
            return "'" + val.replace("'", "''") + "'"
    if not col.nullable:
        col_type_name = type(col.type).__name__.upper()
        if "BOOL" in col_type_name or "INT" in col_type_name:
            return "0"
        if "FLOAT" in col_type_name or "REAL" in col_type_name:
            return "0.0"
        return "''"
    return None


def migrate_sqlite_columns(target_engine: Engine = engine) -> list[tuple[str, str]]:
    """Add any columns newly defined in ORM models to existing SQLite tables."""
    if target_engine.dialect.name != "sqlite":
        return []
    inspector = inspect(target_engine)
    added: list[tuple[str, str]] = []
    with target_engine.begin() as conn:
        for table_name, table in Base.metadata.tables.items():
            if not inspector.has_table(table_name):
                continue
            existing = {c["name"] for c in inspector.get_columns(table_name)}
            for col in table.columns:
                if col.name in existing:
                    continue
                col_type = col.type.compile(dialect=target_engine.dialect)
                default_literal = _sqlite_default_sql(col)
                ddl = f'ALTER TABLE "{table_name}" ADD COLUMN "{col.name}" {col_type}'
                if default_literal is not None:
                    ddl += f" DEFAULT {default_literal}"
                if not col.nullable and default_literal is not None:
                    ddl += " NOT NULL"
                conn.execute(text(ddl))
                added.append((table_name, col.name))
    return added


def init_db(target_engine: Engine = engine):
    from . import models  # noqa: F401
    Base.metadata.create_all(bind=target_engine)
    migrate_sqlite_columns(target_engine)
