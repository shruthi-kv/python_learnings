from fastapi import APIRouter
from ollama import chat
from app.schemas.textAnalyserSchema import TextRequest,AnalysisResponse
import json
from fastapi.responses import StreamingResponse
from pydantic import ValidationError

chatRouter = APIRouter(
    tags=["textAnalyser"]
)

@chatRouter.post("/analyser", response_model =AnalysisResponse)
def analyser(request :TextRequest):
    response = chat(
        model = "gemma3:1b",
        messages = [
            {
                "role" :"system",
                "content": (
                    "Analyse the user's text and return the response in requested format"
                ),
            },
            {"role" :"user",
             "content":request.text}
        ],
        format = AnalysisResponse.model_json_schema()
    )

    analysis = AnalysisResponse.model_validate_json(response.message.content)
    return analysis


@chatRouter.post("/analyser/stream")
def analyser_stream(request: TextRequest):
    def generate_events():
        parts: list[str] = []

        for chunk in chat(
            model = "gemma3:1b",
            messages = [
                {
                    "role": "system",
                    "content": (
                        "Analyse the user's text and return the response in requested format"
                    ),
                },
                {"role": "user", "content": request.text},
            ],
            format = AnalysisResponse.model_json_schema(),
            stream=True,
        ):
            text = chunk.message.content
            parts.append(text)
            yield f"data: {json.dumps({'chunk': text})}\n\n"

        try:
            AnalysisResponse.model_validate_json("".join(parts))
        except ValidationError:
            error = json.dumps({"detail": "The completed response was not valid."})
            yield f"event: error\ndata: {error}\n\n"
            return

        yield "event: complete\ndata: {}\n\n"

    return StreamingResponse(
        generate_events(),
        media_type="text/event-stream",
    )