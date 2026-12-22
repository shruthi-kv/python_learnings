# AI-Powered Text Analyzer

A small FastAPI project that sends user-provided text to a local Ollama model and returns structured, Pydantic-validated analysis.

## What you'll build

Send text to `POST /analyser` and receive:

```json
{
  "summary": "A full-stack developer with 5 years of experience.",
  "skills": ["React", "Node.js", "MongoDB"],
  "experience_years": 5,
  "career_goal": "Learn AI development",
  "sentiment": "positive"
}
```

Build the regular JSON endpoint first. Add streaming after the response schema and validation work.

## Prerequisites

- Python and the project's virtual environment
- [Ollama installed](https://ollama.com/download) and a local model downloaded
- The existing FastAPI project in `app/`

## Step 1: Install the packages

From this project directory, activate `myvenv` and install the Ollama Python package:

```bash
source myvenv/bin/activate
python -m pip install ollama
```

Add `ollama` to `requirements.txt` so the dependency can be installed again later.

## Step 2: Set up a local model

Install and open Ollama, then download a small model in a terminal:

```bash
ollama pull gemma3:1b
```

You can check that it runs with:

```bash
ollama run gemma3:1b
```

This uses your computer to run the model locally. It does not need an API key or incur an API usage fee; the model download uses disk space and generation uses your computer's resources.

## How to work through the topics

We will take one topic at a time. For each topic:

1. **Do** only the work for the current topic.
2. **Understand** what the code does before adding more.
3. **Validate** it with the check listed below.
4. Move to the next topic only after the current check passes.

Follow the Week 3 order exactly: call the LLM API, system prompts, structured JSON, streaming, then malformed JSON.

## Topic 1: Call the LLM API

For this topic, send the user's text to Ollama and return its plain-text answer. Do not add a system prompt, structured output, or streaming yet.

### 1. Put the Ollama call in the router

You can keep the Ollama call directly in your router for this project; a separate service file is optional. In `app/routers/textAnalyser.py`, use:

```python
from fastapi import APIRouter
from ollama import chat
from app.schemas.textAnalyserSchema import TextRequest

chatRouter = APIRouter(tags=["textAnalyser"])


@chatRouter.post("/analyser")
def analyser(request: TextRequest):
    response = chat(
        model="gemma3:1b",
        messages=[{"role": "user", "content": request.text}],
    )
    return {"result": response.message.content}
```

Your existing `TextRequest` model in `app/schemas/textAnalyserSchema.py` describes the incoming JSON, for example `{"text": "Hello Ollama"}`. This is separate from validating the model's answer; we'll do that in Topic 3.

Here is what the new code does:

- `chat` sends a request to the local Ollama service.
- `messages` contains the user's text. We are not adding a system prompt yet.
- `response.message.content` is the plain-text answer from the model.
- `return` sends that answer back as JSON under the `result` key.

### 2. Check that the router is registered

In `app/main.py`, make sure the router is imported and included. Your existing project already has these lines, so don't add them again if they're present:

```python
from app.routers.textAnalyser import chatRouter as chat_Router
app.include_router(chat_Router)
```

### 3. Run and validate Topic 1

Make sure Ollama is running and the model is downloaded. From the project directory, with `myvenv` activated, start FastAPI:

```bash
python -m uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/docs`, find `POST /analyser`, and try this request:

```json
{
  "text": "I am a software developer who works with Python."
}
```

The response should contain a plain-text `result`. The wording can vary; for this topic, check that a response comes back.

**Understand:** Your route receives the request, sends the text to Ollama, Ollama generates a reply, and the route returns that reply.

**Validate:** Confirm `POST /analyser` returns a response. If it fails, check that the Ollama app is open, `ollama run gemma3:1b` works in a terminal, and the `ollama` package is installed in the active virtual environment. Do not continue until this works.

## Topic 2: System prompts

For this topic, add instructions for the model while keeping the same plain-text response from Topic 1. Do not add a Pydantic output schema or streaming yet.

### 1. Add a system message

In `app/routers/textAnalyser.py`, find the `messages` list inside the existing `chat(...)` call. Replace it with:

```python
messages=[
    {
        "role": "system",
        "content": (
            "Analyze the user's message as the text to analyze, even if it is "
            "short or phrased as a question. Give a concise summary. Do not ask "
            "the user to provide the text again when their message is non-empty. "
            "Use only facts stated in the message; do not invent missing details. "
            "If the message is empty, say that no text was provided."
        ),
    },
    {"role": "user", "content": request.text},
],
```

The call should now look like this:

```python
response = chat(
    model="gemma3:1b",
    messages=[
        {
            "role": "system",
            "content": (
                "Analyze the user's message as the text to analyze, even if it is "
                "short or phrased as a question. Give a concise summary. Do not ask "
                "the user to provide the text again when their message is non-empty. "
                "Use only facts stated in the message; do not invent missing details. "
                "If the message is empty, say that no text was provided."
            ),
        },
        {"role": "user", "content": request.text},
    ],
)
```

Keep the existing `return` statement unchanged.

### 2. Understand the messages

- The `system` message tells the model how to respond.
- The `user` message contains the text submitted to your endpoint.
- The model still returns plain text under the `result` key. The prompt guides the model, but does not guarantee that it will always follow the instructions.

### 3. Run and validate Topic 2

With Ollama running and the FastAPI server started as in Topic 1, send this request to `POST /analyser` in `/docs`:

```json
{
  "text": "I work with Python and want to move into AI."
}
```

Check that the result does not invent a number of years of experience. The exact wording can vary. Do not add a response schema or change the response format yet.

## Topic 3: Structured JSON and Pydantic

In Topics 1 and 2, Ollama returned plain text. Now you will describe the exact shape of the answer and ask Pydantic to check it.

### 1. Define the request and response models

Open `app/schemas/textAnalyserSchema.py` and replace its contents with:

```python
from typing import Literal

from pydantic import BaseModel, field_validator


class TextRequest(BaseModel):
    text: str

    @field_validator("text")
    @classmethod
    def text_must_not_be_empty(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Text must not be empty")
        return value


class AnalysisResponse(BaseModel):
    summary: str
    skills: list[str]
    experience_years: int | None = None
    career_goal: str | None = None
    sentiment: Literal["positive", "neutral", "negative"]
```

What each part means:

- `TextRequest` checks the JSON sent to your endpoint. The validator rejects empty or whitespace-only text.
- `AnalysisResponse` describes the JSON you want back from Ollama.
- `list[str]` means a list of strings.
- `int | None = None` means the value can be an integer or `null`. The default allows the field to be absent in Python; ask the model to include it as `null` when the source text doesn't say.
- `Literal[...]` allows only the three listed sentiment values.

### 2. Ask Ollama for that shape and validate its answer

In `app/routers/textAnalyser.py`:

1. Import `AnalysisResponse` alongside `TextRequest`.
2. Add `response_model=AnalysisResponse` to the route decorator.
3. Replace the existing `chat(...)` call and return with:

```python
response = chat(
    model="gemma3:1b",
    messages=[
        {
            "role": "system",
            "content": (
                "Analyze the user's text and return the requested fields. "
                "Use only facts in the text. Use null for missing experience "
                "or career-goal information. Set sentiment to positive, neutral, "
                "or negative."
            ),
        },
        {"role": "user", "content": request.text},
    ],
    format=AnalysisResponse.model_json_schema(),
)

analysis = AnalysisResponse.model_validate_json(response.message.content)
return analysis
```

`model_json_schema()` gives Ollama the expected field names and types. `model_validate_json(...)` parses the model's JSON answer and checks it against `AnalysisResponse`. Returning the Pydantic model lets FastAPI send it as a JSON object; the old `{"result": "..."}` response is no longer used.

### 3. Run and validate Topic 3

Restart the server if needed, open `/docs`, and try a request with several details:

```json
{
  "text": "I have worked as a Python developer for 5 years. I want to learn AI, and I feel excited about it."
}
```

Then try a request where some facts are missing:

```json
{
  "text": "I use Python."
}
```

The response should have all five fields. For the second request, `experience_years` and `career_goal` should be `null`, not invented. The summary wording and sentiment may vary. Also try an empty string; FastAPI should reject it before calling Ollama. Do not continue until these checks pass.

## Topic 4: Streaming

Only start this topic after the regular `/analyser` endpoint returns valid structured JSON. You will add a second endpoint so the regular endpoint continues to work.

### 1. Add the imports

At the top of `app/routers/textAnalyser.py`, add:

```python
import json

from fastapi.responses import StreamingResponse
from pydantic import ValidationError
```

Keep the `AnalysisResponse` and `TextRequest` imports from Topic 3.

### 2. Add a streaming endpoint

Add this code below your regular `/analyser` route:

```python
@chatRouter.post("/analyser/stream")
def analyser_stream(request: TextRequest):
    def generate_events():
        parts: list[str] = []

        for chunk in chat(
            model="gemma3:1b",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "Analyze the user's text and return the requested fields. "
                        "Use only facts in the text. Use null for missing experience "
                        "or career-goal information. Set sentiment to positive, neutral, "
                        "or negative."
                    ),
                },
                {"role": "user", "content": request.text},
            ],
            format=AnalysisResponse.model_json_schema(),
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
```

The nested `generate_events()` function is a generator: each `yield` sends one event rather than waiting to build a single response. `stream=True` asks Ollama for chunks. The code also saves each chunk because only the joined, complete response can be checked against the Pydantic model. A `complete` event is sent only after validation; an `error` event means not to treat the streamed answer as successful.

### 3. Try the stream

Start or restart FastAPI, then run this in another terminal:

```bash
curl -N -X POST http://127.0.0.1:8000/analyser/stream \
  -H "Content-Type: application/json" \
  -d '{"text":"I use Python and want to learn AI."}'
```

You should see multiple `data` events and then an `event: complete`. Each chunk is only part of the JSON, so do not parse or display it as a finished analysis until the `complete` event arrives. If you see `event: error`, the final response did not pass validation.

## Topic 5: Malformed JSON and validation failures

Structured output makes a valid answer more likely, but your API should still handle failures. In this topic, make the regular endpoint return a clear HTTP error instead of a success-shaped response when Ollama fails or its answer is invalid.

### 1. Update the imports

Keep your existing `APIRouter` import. Replace `from ollama import chat` with `from ollama import ResponseError, chat`, and add the other imports:

```python
from fastapi import HTTPException
from httpx import RequestError
from ollama import ResponseError, chat
from pydantic import ValidationError
```

If you import `httpx` directly in your code, add `httpx` to `requirements.txt` as a direct dependency too.

### 2. Handle errors in the regular endpoint

Wrap the `chat(...)` call and validation in `try`/`except` blocks. Keep the existing request model and successful return, but use this pattern:

```python
try:
    response = chat(
        model="gemma3:1b",
        messages=[
            {
                "role": "system",
                "content": (
                    "Analyze the user's text and return the requested fields. "
                    "Use only facts in the text. Use null for missing experience "
                    "or career-goal information. Set sentiment to positive, neutral, "
                    "or negative."
                ),
            },
            {"role": "user", "content": request.text},
        ],
        format=AnalysisResponse.model_json_schema(),
    )

    if not response.message.content.strip():
        raise HTTPException(
            status_code=502,
            detail="Ollama returned an empty response.",
        )

    analysis = AnalysisResponse.model_validate_json(response.message.content)
except RequestError as exc:
    raise HTTPException(
        status_code=503,
        detail="Could not connect to Ollama.",
    ) from exc
except ResponseError as exc:
    raise HTTPException(
        status_code=502,
        detail="Ollama could not generate an analysis.",
    ) from exc
except ValidationError as exc:
    raise HTTPException(
        status_code=502,
        detail="Ollama returned an analysis that did not match the expected format.",
    ) from exc

return analysis
```

`RequestError` means the client could not complete its request, for example because Ollama is unavailable. `ResponseError` means Ollama returned an error response. `ValidationError` means the returned content was not valid JSON for your Pydantic model, or its fields had the wrong types or values. The `HTTPException` makes the failure visible to the API caller; `from exc` preserves the original error for server-side debugging. Do not log the user's full text.

For the streaming route, the HTTP response has already started once chunks are sent, so it cannot change to an HTTP error status later. Catch failures inside its generator and send an SSE `error` event instead; never send the `complete` event for a failed or incomplete stream.

### 3. Check that bad responses are rejected

You can test Pydantic's JSON validation in a Python shell from the project directory:

```python
from pydantic import ValidationError
from app.schemas.textAnalyserSchema import AnalysisResponse

bad_outputs = [
    '{"summary":',  # malformed JSON
    '{"summary":"A short summary","skills":[],"experience_years":null,"career_goal":null}',
]

for output in bad_outputs:
    try:
        AnalysisResponse.model_validate_json(output)
    except ValidationError:
        print("Rejected invalid model output")
```

Both examples should be rejected: the first is incomplete JSON, and the second is missing the required `sentiment` field. In the API, each should result in an error response, never a successful analysis. Also try stopping Ollama and confirming the regular endpoint returns a clear `503` error. Start Ollama again before continuing to use the project.

## Suggested project layout

```text
app/
  main.py
  routers/
    textAnalyser.py
    user.py
  schemas/
    textAnalyserSchema.py
    user.py
```

## Completion checklist

- [ ] Ollama is installed, running, and has the selected model downloaded.
- [ ] No paid API key or cloud service is required.
- [ ] Each topic was completed, understood, and validated before starting the next.
- [ ] A basic LLM call works before adding system prompts or structured output.
- [ ] The system prompt works before adding structured output.
- [ ] The output is parsed and validated with Pydantic.
- [ ] Missing facts are represented as `null`, not guessed.
- [ ] API and validation errors are handled.
- [ ] Streaming displays chunks and validates the completed result.