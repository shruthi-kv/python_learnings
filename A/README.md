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

Extend `app/schemas/textAnalyserSchema.py` with the response model:

- Keep `TextRequest` for the incoming text; reject empty or whitespace-only input.
- Add an `AnalysisResponse` model containing:
  - `summary: str`
  - `skills: list[str]`
  - `experience_years: int | None`
  - `career_goal: str | None`
  - `sentiment`: restricted to `"positive"`, `"neutral"`, or `"negative"`

Use `None` for information that is not present in the input. Pass this Pydantic model's JSON schema to Ollama as the `format` argument, then validate the returned JSON with Pydantic. Return the parsed model rather than unvalidated free-form text.

**Understand:** The schema defines the response shape, and Pydantic checks that the returned values have the expected types and constraints.

**Validate:** Test text containing all fields and text with missing facts. Confirm the result matches the schema and missing values are `null`. Do not continue until both pass.

## Topic 4: Streaming

After the regular endpoint returns correctly structured and validated responses, add a separate endpoint, such as `POST /analyser/stream`.

1. Use Ollama's streaming chat API and send generated text chunks as they arrive.
2. Use FastAPI `StreamingResponse`; Server-Sent Events are one option for browser clients.
3. Treat chunks as partial text: an individual chunk is not necessarily valid JSON.
4. Assemble the complete result and validate it with the Pydantic response model before treating it as a successful analysis.

**Understand:** Streaming delivers pieces of the response over time; an incomplete piece is not a complete JSON document.

**Validate:** Confirm the client receives chunks as they arrive and the completed result passes Pydantic validation.

## Topic 5: Malformed JSON and validation failures

Add explicit handling for failures after the previous topics work. Ollama's structured output format helps constrain the response, but also check for:

- Ollama being unavailable or the selected model not being installed.
- A refused response or a missing result.
- JSON parsing or Pydantic validation errors if you parse raw JSON yourself.
- A stream that ends before a complete result is received.

If parsing or validation fails, return a clear error rather than a success-shaped response. Log useful diagnostic information without logging secrets or unnecessary user text, and avoid retry loops.

**Understand:** Invalid JSON, valid JSON with the wrong shape, and API failures are different kinds of errors.

**Validate:** Test a bad JSON string and a JSON object with a missing or incorrectly typed field. Confirm neither is returned as a successful analysis.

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