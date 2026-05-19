from sqlalchemy import create_engine, text
from sqlalchemy.orm import declarative_base, sessionmaker

from .settings import get_settings


settings = get_settings()
SQLALCHEMY_DATABASE_URL = settings.database_url

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False} if SQLALCHEMY_DATABASE_URL.startswith("sqlite") else {},
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def bootstrap_database() -> None:
    Base.metadata.create_all(bind=engine)

    if engine.dialect.name != "sqlite":
        return

    required_profile_columns = {
        "district": "VARCHAR",
        "minority_community": "VARCHAR",
        "course": "VARCHAR",
        "institution": "VARCHAR",
        "documents": "JSON",
    }

    with engine.begin() as connection:
        existing_columns = {
            row[1] for row in connection.execute(text("PRAGMA table_info(user_profiles)")).fetchall()
        }
        for column_name, sql_type in required_profile_columns.items():
            if column_name not in existing_columns:
                connection.execute(text(f"ALTER TABLE user_profiles ADD COLUMN {column_name} {sql_type}"))


# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
