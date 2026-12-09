from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db import get_db
from app.schemas.user import CreateUserSchema,UserResponseSchema
from app.models.user import Users



userRouter = APIRouter(
    prefix ="/users",
    tags =["users"]
)

@userRouter.post("/", response_model =UserResponseSchema)
def create_user_router(input : CreateUserSchema, db:Session = Depends(get_db)):
    newUser =Users(
        name = input.name,
        email = input.email
    )

    db.add(newUser)
    db.commit()
    db.refresh(newUser)

    return newUser

