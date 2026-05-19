from datetime import datetime
from sqlalchemy import Column, Integer, String, JSON, DateTime, Text
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()


class Project(Base):
    """멀티미디어 생성 프로젝트 테이블."""

    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(100), nullable=False, default="Untitled Project")
    prompt = Column(String(1000), nullable=False)
    status = Column(
        String(20), default="processing"
    )  # processing | completed | failed
    assets = Column(
        JSON, nullable=True
    )  # {"images": path, "audio": path, "video": path, "final": path}
    share_url = Column(Text, nullable=True)  # 클라우드 공개 URL
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "prompt": self.prompt,
            "status": self.status,
            "assets": self.assets,
            "share_url": self.share_url,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
