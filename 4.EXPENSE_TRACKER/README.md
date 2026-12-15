# Expense Tracker API

A REST API built with FastAPI for managing users and expenses. The application uses SQLAlchemy with SQLite for persistence and includes Pydantic schemas for request validation and response serialization.

## Features

- Create, read, update, and delete users
- Create, read, update, and delete expenses
- Search users by username
- Search expenses by title
- Store data in a local SQLite database
- Hash user passwords with Argon2
- Use Pydantic DTO models for API validation
- Automatic Swagger UI and ReDoc documentation

## Tech Stack

- Python
- FastAPI
- Uvicorn
- SQLAlchemy
- SQLite
- Pydantic
- Argon2-CFFI
- python-jose

## Project Structure

```text
4.EXPENSE_TRACKER/
├── app/
│   ├── core/
│   │   ├── db.py          # SQLite engine, sessions, and get_db dependency
│   │   ├── jwt_helper.py  # JWT token creation and verification
│   │   └── security.py    # Argon2 password hashing and verification
│   ├── models/
│   │   ├── expense.py     # SQLAlchemy Expense model
│   │   └── user.py        # SQLAlchemy User model
│   ├── routers/
│   │   ├── expense.py     # Expense endpoints
│   │   └── user.py        # User endpoints
│   ├── schemas/
│   │   ├── api_response.py
│   │   ├── expense.py
│   │   └── user.py
│   └── main.py            # FastAPI application entry point
├── expense.db             # SQLite database
├── requirements.txt
└── README.md
```

## Prerequisites

- Python 3.10 or newer
- `pip`

## Installation

Run these commands from the repository root.

### 1. Enter the project directory

```bash
cd 4.EXPENSE_TRACKER
```

### 2. Create a virtual environment

macOS/Linux:

```bash
python3 -m venv venv
```

Windows:

```powershell
py -m venv venv
```

### 3. Activate the virtual environment

macOS/Linux:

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

### 4. Install dependencies

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Running the API

Start the development server from the `4.EXPENSE_TRACKER` directory:

```bash
uvicorn app.main:app --reload
```

The API will be available at:

- API: http://127.0.0.1:8000
- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc
- OpenAPI JSON: http://127.0.0.1:8000/openapi.json

Stop the server with `Ctrl+C`.

To make the server accessible externally:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

## Database

The application uses SQLite and connects to:

```text
sqlite:///./expense.db
```

The database file is `4.EXPENSE_TRACKER/expense.db`.

At startup, FastAPI creates database tables if they do not exist. It also checks existing users and converts plain-text passwords to Argon2 hashes.

## API Routes

### Root

| Method | Path | Description |
| --- | --- | --- |
| `GET` | `/` | Root health/message endpoint |

### Users

| Method | Path | Description |
| --- | --- | --- |
| `POST` | `/users/` | Create a user |
| `GET` | `/users/` | Retrieve all users |
| `GET` | `/users/search?username=<value>` | Search users by username |
| `GET` | `/users/{user_id}` | Retrieve a user by ID |
| `PUT` | `/users/{user_id}` | Update a user |
| `DELETE` | `/users/{user_id}` | Delete a user |

### Expenses

| Method | Path | Description |
| --- | --- | --- |
| `POST` | `/expenses/` | Create an expense |
| `GET` | `/expenses/` | Retrieve all expenses |
| `GET` | `/expenses/search?title=<value>` | Search expenses by title |
| `GET` | `/expenses/{expense_id}` | Retrieve an expense by ID |
| `PUT` | `/expenses/{expense_id}` | Update an expense |
| `DELETE` | `/expenses/{expense_id}` | Delete an expense |

## Request Examples

### Create a User

```bash
curl -X POST http://127.0.0.1:8000/users/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "shruthi",
    "email": "shruthi@example.com",
    "password": "secure123"
  }'
```

User password requirements:

- Minimum length: 8 characters
- Username maximum length: 50 characters
- Username and email must be unique

### Get All Users

```bash
curl http://127.0.0.1:8000/users/
```

### Search Users

```bash
curl "http://127.0.0.1:8000/users/search?username=shr"
```

### Get a User by ID

```bash
curl http://127.0.0.1:8000/users/1
```

### Update a User

```bash
curl -X PUT http://127.0.0.1:8000/users/1 \
  -H "Content-Type: application/json" \
  -d '{
    "username": "shruthi_kv",
    "email": "shruthi.kv@example.com",
    "password": "newsecure123"
  }'
```

### Delete a User

```bash
curl -X DELETE http://127.0.0.1:8000/users/1
```

### Create an Expense

```bash
curl -X POST http://127.0.0.1:8000/expenses/ \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Lunch",
    "amount": 450.50,
    "description": "Lunch with colleagues",
    "show": true
  }'
```

Expense field requirements:

- `title`: 1–50 characters
- `amount`: floating-point number
- `description`: required string
- `show`: optional boolean, defaults to `true`

### Get All Expenses

```bash
curl http://127.0.0.1:8000/expenses/
```

### Search Expenses

```bash
curl "http://127.0.0.1:8000/expenses/search?title=lunch"
```

### Get an Expense by ID

```bash
curl http://127.0.0.1:8000/expenses/1
```

### Update an Expense

```bash
curl -X PUT http://127.0.0.1:8000/expenses/1 \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Team Lunch",
    "amount": 500.00,
    "description": "Lunch with the full team",
    "show": true
  }'
```

### Delete an Expense

```bash
curl -X DELETE http://127.0.0.1:8000/expenses/1
```

## API Response Format

Successful endpoints use the `ApiResponse` format:

```json
{
  "status": "success",
  "message": "Expenses retrieved successfully",
  "data": {}
}
```

The root endpoint uses a separate simple response:

```json
{
  "message": "hello from root",
  "status": 200
}
```

## Data Models

### User

The `users` table contains:

| Column | Type | Notes |
| --- | --- | --- |
| `id` | Integer | Primary key |
| `username` | String | Unique, required |
| `email` | String | Unique, required |
| `password` | String | Argon2-hashed password |
| `created_at` | DateTime | Created automatically |

User API responses do not expose the password.

### Expense

The `expenses` table contains:

| Column | Type | Notes |
| --- | --- | --- |
| `id` | Integer | Primary key |
| `title` | String | Required |
| `description` | String | Optional |
| `show` | Boolean | Defaults to `true` |
| `amount` | Float | Required |
| `created_at` | DateTime | Created automatically |

## Password Security

Password utilities are implemented in `app/core/security.py` using Argon2:

- `hash_password(password)` creates a password hash
- `verify_password(password, password_hash)` verifies a password

New users receive hashed passwords before being stored. The application startup process also upgrades existing plain-text passwords where needed.

## JWT Support

`app/core/jwt_helper.py` contains helpers for creating and verifying HS256 JWT access tokens:

- Secret key: configurable constant
- Algorithm: `HS256`
- Default expiry: 30 minutes

JWT protection is not currently attached to the user or expense routes.

## Development Notes

- Database sessions are provided through FastAPI's `Depends(get_db)` dependency.
- SQLAlchemy database operations use synchronous sessions.
- Pydantic schemas use `from_attributes=True` for conversion from SQLAlchemy objects.
- Duplicate usernames and emails produce HTTP `409 Conflict` responses.
- Missing users and expenses produce HTTP `404 Not Found` responses.
- Search operations perform case-insensitive partial matching.

## Troubleshooting

### Port 8000 is already in use

```bash
uvicorn app.main:app --reload --port 8001
```

### Module not found

Run Uvicorn from `4.EXPENSE_TRACKER` and confirm the virtual environment is active:

```bash
cd 4.EXPENSE_TRACKER
source venv/bin/activate
python -c "import app.main"
```

### Database changes are not appearing

Stop the server, verify `expense.db` is in `4.EXPENSE_TRACKER`, and restart Uvicorn. If schema or migration changes are required, a database migration tool should be added.

### PowerShell activation is blocked

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
venv\Scripts\Activate.ps1
```

## Security Recommendations

Before deploying this project:

- Move the JWT secret key to an environment variable
- Add authentication and authorization dependencies to protected routes
- Configure CORS for trusted frontend origins
- Use PostgreSQL or another production database
- Add database migrations with Alembic
- Add validation for stronger passwords and valid email addresses
- Use HTTPS and appropriate secret-management tools
