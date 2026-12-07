from app.repositories.user import create_user
from sqlalchemy.orm import Session

def create_user_service(db: Session, user_data):

    return create_user(db,user_data)