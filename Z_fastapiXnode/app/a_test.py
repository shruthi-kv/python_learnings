from .a_usermodel import User
from .a_db import Base,engine
from sqlalchemy import inspect

Base.metadata.create_all(bind=engine)

inspector = inspect(engine)

print("tbales created")
