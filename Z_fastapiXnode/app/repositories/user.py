from sqlalchemy.orm import Session
from app.models.users import Users


def create_user(db: Session, user_data):

    new_user = Users(
        username = user_data.username,
        email = user_data.email
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user

