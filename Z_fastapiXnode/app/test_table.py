from app.db import Base, myengine
from app.models.users import Users
from app.models.posts import posts
from sqlalchemy import inspect


Base.metadata.create_all(bind=myengine)

inspector = inspect(myengine)

print("Available tables:", inspector.get_table_names())

print("tables created")
