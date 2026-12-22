# FastAPI Learning Project

This project is a beginner-friendly FastAPI application for learning API development in Python. It demonstrates application setup, routers, Pydantic models, layered folder structure, authentication-style endpoints, and example user operations.

The project is currently a learning scaffold: several routes, repositories, services, and models are placeholders and do not yet connect to a database or provide complete authentication.

## Table of Contents

- [What You Will Learn](#what-you-will-learn)
- [Technology Stack](#technology-stack)
- [Prerequisites](#prerequisites)
- [Installation from Scratch](#installation-from-scratch)
- [Running the Application](#running-the-application)
- [API Documentation](#api-documentation)
- [API Routes](#api-routes)
- [Making API Requests](#making-api-requests)
- [Project Structure](#project-structure)
- [Application Architecture](#application-architecture)
- [Schemas and Models](#schemas-and-models)
- [Development Workflow](#development-workflow)
- [Testing](#testing)
- [Current Limitations](#current-limitations)
- [Suggested Next Steps](#suggested-next-steps)
- [Troubleshooting](#troubleshooting)

## What You Will Learn

- Creating a FastAPI application
- Organizing endpoints with `APIRouter`
- Including routers in the main application
- Returning Pydantic response models
- Validating request data with Pydantic
- Separating routes, schemas, services, repositories, and models
- Running a development server with Uvicorn
- Using automatic Swagger and ReDoc documentation

## Technology Stack

| Technology | Purpose |
| --- | --- |
| [FastAPI](https://fastapi.tiangolo.com/) | Web framework and OpenAPI generation |
| [Uvicorn](https://www.uvicorn.org/) | ASGI development server |
| [Pydantic](https://docs.pydantic.dev/) | Request and response data validation |
| [SQLAlchemy](https://www.sqlalchemy.org/) | Database toolkit for future database integration |
| [python-jose](https://python-jose.readthedocs.io/) | JWT and cryptographic operations |
| [Argon2-CFFI](https://argon2-cffi.readthedocs.io/) | Password hashing support |

## Prerequisites

- Python 3.10 or newer
- `pip`
- A terminal or command prompt
- A browser or API client such as Postman, Insomnia, or `curl`

Check your Python installation:

```bash
python3 --version
```

## Installation from Scratch

These instructions start from the repository root.

### 1. Navigate to the Project

```bash
cd 5.FASTAPI
```

### 2. Create a Virtual Environment

macOS or Linux:

```bash
python3 -m venv venv
```

Windows:

```powershell
py -m venv venv
```

Using a virtual environment prevents project packages from changing the system Python installation.

### 3. Activate the Virtual Environment

macOS or Linux:

```bash
source venv/bin/activate
```

Windows Command Prompt:

```bat
venv\Scripts\activate.bat
```

Windows PowerShell:

```powershell
venv\Scripts\Activate.ps1
```

The environment name, usually `(venv)`, appears in the terminal prompt after activation.

### 4. Install Dependencies

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

The dependencies in `requirements.txt` are:

```text
fastapi[standard]
sqlalchemy
python-jose[cryptography]
argon2-cffi
```

### 5. Verify the Installation

```bash
python -c "import fastapi, sqlalchemy, jose, argon2; print('Dependencies installed successfully')"
```

## Running the Application

Start Uvicorn from the `5.FASTAPI` directory:

```bash
uvicorn app.main:app --reload
```

The `--reload` option restarts the server whenever Python source files change.

The server listens on `127.0.0.1:8000` by default. To access it from another machine or container, add a host:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Stop the server with `Ctrl+C`.

## API Documentation

FastAPI automatically creates interactive API documentation:

| Interface | URL |
| --- | --- |
| Swagger UI | http://127.0.0.1:8000/docs |
| ReDoc | http://127.0.0.1:8000/redoc |
| OpenAPI JSON | http://127.0.0.1:8000/openapi.json |

Swagger UI allows you to inspect and execute endpoints directly in the browser.

## API Routes

| Method | Path | Description | Current Behavior |
| --- | --- | --- | --- |
| `GET` | `/` | Application health/root endpoint | Returns `ApiResponse` JSON |
| `POST` | `/auth/login` | Login endpoint | Returns a success message |
| `POST` | `/auth/register` | Registration endpoint | Returns a success message |
| `GET` | `/users/` | User collection | Placeholder; returns `None` |
| `POST` | `/users/` | Create a user | Placeholder; returns `None` |
| `PUT` | `/users/` | Update a user | Placeholder; returns `None` |

### Root Response

The root endpoint returns:

```json
{
  "message": "Hello from root URL",
  "success": true,
  "status": "OK"
}
```

### Authentication Responses

Login:

```json
{
  "message": "Auhenticated successfully"
}
```

Registration:

```json
{
  "message": "registered the user",
  "status": 200
}
```

## Making API Requests

Use `curl` to call the running API.

Get the root response:

```bash
curl http://127.0.0.1:8000/
```

Login:

```bash
curl -X POST http://127.0.0.1:8000/auth/login
```

Register:

```bash
curl -X POST http://127.0.0.1:8000/auth/register
```

Call a user endpoint:

```bash
curl http://127.0.0.1:8000/users/
```

Create a user with JSON when implementing the placeholder endpoint:

```bash
curl -X POST http://127.0.0.1:8000/users/ \
  -H "Content-Type: application/json" \
  -d '{
    "firstName": "Shruthi",
    "lastName": "KV",
    "age": 25,
    "city": "Hyderabad",
    "isActive": true
  }'
```

## Project Structure

```text
5.FASTAPI/
├── app/
│   ├── core/
│   │   ├── db.py             # Database configuration placeholder
│   │   ├── helpers.py        # Shared helper placeholder
│   │   └── image_upload.py   # Image upload placeholder
│   ├── models/
│   │   └── expense.py        # Expense model placeholder
│   ├── repositories/
│   │   └── user_repo.py      # User data-access placeholder
│   ├── routers/
│   │   ├── auth.py           # Authentication routes
│   │   ├── expense.py        # Expense router placeholder
│   │   └── user.py           # User routes
│   ├── schemas/
│   │   ├── api.py            # Common API response model
│   │   ├── expense.py        # Expense request/response models
│   │   └── user.py           # User DTO
│   ├── services/
│   │   ├── auth_service.py    # Authentication service placeholder
│   │   └── expense_service.py # Expense service placeholder
│   └── main.py               # FastAPI entry point
├── test/
│   ├── routers/
│   │   └── auth.py           # Authentication test placeholder
│   └── services/
│       └── auth.py           # Authentication service test placeholder
├── requirements.txt          # Project dependencies
└── README.md
```

The existing `venv/` directory is an environment-specific virtual environment. It should generally not be committed to source control.

## Application Architecture

The project follows a layered layout:

1. **Routers** receive HTTP requests and select an operation.
2. **Schemas** validate request bodies and describe response data.
3. **Services** contain business logic.
4. **Repositories** handle database and persistence operations.
5. **Models** represent application or database entities.
6. **Core** modules contain configuration and shared infrastructure.

The main application is created in `app/main.py`:

```python
app = FastAPI(
    title="Python Learning",
    description="This is python tutorial",
    version="1.0",
)

app.include_router(auth_router)
app.include_router(user_router)
```

## Schemas and Models

### API Response

`app/schemas/api.py` defines a common JSON response shape:

```python
class ApiResponse(BaseModel):
    message: str
    success: bool
    status: str
```

### User DTO

`app/schemas/user.py` validates user data:

| Field | Type | Rule |
| --- | --- | --- |
| `firstName` | `str` | 2–100 characters |
| `lastName` | `str` | Required |
| `age` | `int` | Required |
| `city` | `str` | Required |
| `isActive` | `bool` | Defaults to `True` |

Example:

```python
{
    "firstName": "Shruthi",
    "lastName": "KV",
    "age": 25,
    "city": "Hyderabad",
    "isActive": True
}
```

### Expense Schemas

`app/schemas/expense.py` contains `ExpenseRequest` and `ExpenseResponse` Pydantic models. Both require `title` and `description`; the response also includes `created_date`.

## Development Workflow

Recommended workflow:

1. Activate the virtual environment.
2. Start Uvicorn with `--reload`.
3. Add or modify routers under `app/routers/`.
4. Add Pydantic models under `app/schemas/`.
5. Put business logic under `app/services/`.
6. Put database operations under `app/repositories/`.
7. Include any new router in `app/main.py`.
8. Verify the endpoint in Swagger UI.

FastAPI validates Pydantic request models automatically and generates validation errors when request data is invalid.

## Testing

The `test/` directory currently contains placeholder Python files rather than runnable automated test suites.

Before adding tests, install a test framework:

```bash
python -m pip install pytest httpx
```

Example test command:

```bash
pytest -v
```

Place test files in Python modules whose names begin with `test_`, for example `test/test_root.py`, so pytest can discover them.

## Current Limitations

- User list, create, and update endpoints are placeholders.
- Authentication endpoints return static responses.
- No database is configured.
- Password hashing and JWT handling are not implemented.
- Test files do not contain executable test cases.
- The expense, core, repository, and service modules contain placeholders or empty implementations.
- Several routes shown in comments in `app/main.py` are not active.

## Suggested Next Steps

- Add SQLAlchemy database setup and environment configuration.
- Implement user repository CRUD operations.
- Add password hashing and JWT authentication.
- Add request and response schemas for auth endpoints.
- Implement expense CRUD routes.
- Add pytest test coverage.
- Add `.gitignore` entries for `venv/`, `__pycache__/`, `.env`, and local database files.
- Use environment variables for secrets and database URLs.
- Add pagination and proper HTTP status codes.
- Replace placeholder `pass` implementations.

## Troubleshooting

### `uvicorn: command not found`

Activate the virtual environment and install dependencies:

```bash
source venv/bin/activate
python -m pip install -r requirements.txt
```

On Windows, activate with `venv\Scripts\activate`.

### Port 8000 Is Already in Use

Start Uvicorn on another port:

```bash
uvicorn app.main:app --reload --port 8001
```

### Module Import Error

Run Uvicorn from the `5.FASTAPI` directory and confirm the virtual environment is active:

```bash
cd 5.FASTAPI
source venv/bin/activate
python -c "import app.main"
```

### Changes Are Not Appearing

Ensure Uvicorn is running with `--reload`, and save the Python file before sending another request.

### PowerShell Cannot Activate the Virtual Environment

Allow scripts for the current user:

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
venv\Scripts\Activate.ps1
```
