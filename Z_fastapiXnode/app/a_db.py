from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base



DATABASE_URL = "sqlite:///./A.db"

engine = create_engine(
    DATABASE_URL,
    connect_args = {"check_same_thread" : False}
)

session = sessionmaker(
    autocommit = False,
    autoFlush = False,
    bind = engine
)

def get_db():
    db = session()
    try:
        yield db
    finally:
        db.close()


Base= declarative_base()