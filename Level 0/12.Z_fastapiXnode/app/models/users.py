from ..db import Base
from sqlalchemy import Column,Integer, String, Float, DateTime
from datetime import datetime





class Users(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key= True)
    username = Column(String, unique = True)
    email = Column(String, unique= True)
    password = Column(String)
    create_at = Column(DateTime, nullable= False, default = datetime.utcnow)

