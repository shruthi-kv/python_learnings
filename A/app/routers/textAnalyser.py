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
            {
                "role" :"system",
                "content": (
                    "Analyze the user's message as the text to analyze, even if it is "
                    "short or phrased as a question. Give a concise summary. Do not ask "
                    "the user to provide the text again when their message is non-empty. "
                    "Use only facts stated in the message; do not invent missing details. "
                    "If the message is empty, say that no text was provided."
                ),
            },
            {"role" :"user",
             "content":request.text}
        ]
    )
    return {"result":response.message.content}