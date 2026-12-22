from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db import get_db
from app.models.posts import posts
from app.schemas.post import createPostSchema,createPostResponseObject

postrouter = APIRouter(
    prefix = "/posts",
    tags = ["posts"]
)

@postrouter.post("/", response_model =createPostResponseObject)
def create_post_router( post_Data :createPostSchema, db:Session = Depends(get_db) ):
    new_posts = posts(
        title = post_Data.title,
        description = post_Data.description
    )

    db.add(new_posts)
    db.commit()
    db.refresh(new_posts)

    return new_posts