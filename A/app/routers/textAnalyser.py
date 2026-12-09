from fastapi import APIRouter
from ollama import chat
from app.schemas.textAnalyserSchema import TextRequest


chatRouter = APIRouter(
    tags=["textAnalyser"]
)

@chatRouter.post("/analyser")
def analyser(request :TextRequest):
    response = chat(
        model = "gemma3:1b",
        messages = [
            {"role" :"user",
             "content":request.text}
        ]
    )
    return {"result":response.message.content}