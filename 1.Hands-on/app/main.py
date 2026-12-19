from fastapi import FastAPI
from app.db import Base, engine
from app.models.user import Users
from app.routers.user import userRouter as user_Router
from app.routers.textAnalyser import chatRouter as chat_Router

Base.metadata.create_all(bind=engine)

app = FastAPI()
app.include_router(user_Router)
app.include_router(chat_Router)

@app.get('/')
def rootURL():
    return {
        "message" : "Hello from root URL"
    }
