from fastapi import FastAPI
from app.routers.user import router as user_router


app = FastAPI()
app.include_router(user_router)


@app.get("/")
def root():
    return {
        "message" :" hello from root URL"
    }