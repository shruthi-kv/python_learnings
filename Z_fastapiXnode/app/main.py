from fastapi import FastAPI
from app.routers.user import router as user_router
from app.routers.posts import postrouter as post_router

app = FastAPI()
app.include_router(user_router)
app.include_router(post_router)


@app.get("/")
def root():
    return {
        "message" :" hello from root URL"
    }