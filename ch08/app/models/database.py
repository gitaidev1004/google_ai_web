from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from app.core.config import settings
from app.models.project import Base

engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,
    connect_args=(
        {}
        if settings.DATABASE_URL.startswith("postgresql")
        else {"check_same_thread": False}
    ),
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def init_db():
    """테이블을 생성합니다 (존재하지 않을 경우)."""
    Base.metadata.create_all(bind=engine)


def get_db():
    """FastAPI Depends용 DB 세션 제너레이터."""
    db: Session = SessionLocal()
    try:
        yield db
    finally:
        db.close()
