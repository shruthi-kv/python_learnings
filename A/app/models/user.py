from app.db import Base
from sqlalchemy import Column, Integer, String, DateTime
from datetime import datetime


class Users(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key = True)
    name = Column(String, unique = True)
    email = Column(String, unique = True)
    created_at = Column(DateTime,nullable=False, default = datetime.utcnow)
