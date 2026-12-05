from app.db import Base
from datetime import datetime
from sqlalchemy import Column,Integer, String, DateTime


class posts(Base):
    __tablename__ = "posts"
    id = Column(Integer, primary_key = True)
    title = Column(String(100), nullable = False)
    description = Column(String(500), nullable = False)
    created_at = Column(DateTime, nullable =False, default = datetime.utcnow)

