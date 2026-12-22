from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db import get_db
from app.models.users import Users
from app.schemas.user import CreateUserSchema,ResponseSchema

router = APIRouter(
    prefix="/users",
    tags=["users"]
)

@router.post("/", response_model =ResponseSchema)
def create_user(user_data :CreateUserSchema, db:Session= Depends(get_db)):
    new_user = Users(
        username = user_data.username,
        password = user_data.password
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user