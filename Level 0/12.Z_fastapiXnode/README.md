# FastAPI Application – Setup from Scratch

This document explains how to create a FastAPI application from scratch, configure a virtual environment, install dependencies, organize the project structure, connect a SQLite database using SQLAlchemy, and develop REST API endpoints using a layered architecture.

# Part 1: FastAPI Setup and Database Configuration

## 1. Create a Project Directory

Create a new directory for your FastAPI project.

```bash
mkdir fastapi-project
cd fastapi-project
```

This will be the root directory of the application.

## 2. Create a Virtual Environment

A virtual environment keeps project dependencies isolated from other Python projects.

```bash
python3 -m venv myvenv
```

This creates a virtual environment named `myvenv`.

## 3. Activate the Virtual Environment

For macOS/Linux:

```bash
source myvenv/bin/activate
```

For Windows:

```bash
myvenv\Scripts\activate
```

Once activated, the terminal displays the environment name:

```bash
(myvenv)
```

To deactivate the environment:

```bash
deactivate
```

## 4. Create the Initial Project Structure

Create an `app` directory and a `main.py` file inside it.

```bash
mkdir app
touch app/main.py
```

Initial structure:

```text
fastapi-project/
│
├── myvenv/
│
└── app/
    └── main.py
```

## 5. Create requirements.txt

At the root level, create a file named `requirements.txt`.

```bash
touch requirements.txt
```

Add the required Python packages:

```text
fastapi
uvicorn
sqlalchemy
```

**What are these packages?**

- `fastapi` – Framework used to build APIs.
- `uvicorn` – ASGI server used to run the FastAPI application.
- `sqlalchemy` – ORM used to interact with databases using Python objects.

For SQLite with SQLAlchemy's synchronous engine, no additional database driver is needed.

## 6. Install Dependencies

Make sure:
- You are inside the project root directory.
- The virtual environment is activated.
- `requirements.txt` exists.

Run:

```bash
python -m pip install -r requirements.txt
```

To verify installed packages:

```bash
python -m pip list
```

**Note:** If your IDE displays unresolved import warnings, select the correct virtual environment/interpreter and install the packages.

## 7. Create the First FastAPI Application

Open `app/main.py` and add:

```python
from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def root():
    return {
        "message": "Hello from FastAPI!"
    }
```

**Understanding the code:**

1. Import the `FastAPI` class.
2. Create an application object using `FastAPI()`.
3. Define a GET endpoint using `@app.get("/")`.
4. When someone accesses the root URL, the `root()` function executes.
5. Return a JSON response.

## 8. Run the Application Using Uvicorn

Execute this command from the project root directory:

```bash
uvicorn app.main:app --reload
```

Understanding the command:

- `uvicorn` – Starts the ASGI server.
- `app.main` – Refers to the `main.py` file inside the `app` directory.
- `:app` – Refers to the FastAPI application object.
- `--reload` – Automatically restarts the server when code changes.

The application will be available at:

```text
http://127.0.0.1:8000
```

Useful URLs:

| URL | Purpose |
|---|---|
| `/` | Root endpoint |
| `/docs` | Swagger UI documentation |
| `/redoc` | ReDoc API documentation |

At this stage, the basic FastAPI application is running successfully!

---

# Part 2: Organizing the Application

## 9. Create Project Folders

As the application grows, keeping everything inside `main.py` becomes difficult.

To maintain a clean architecture, separate the application into different folders based on responsibilities.

Create the following structure:

```text
fastapi-project/
│
├── myvenv/
├── requirements.txt
│
└── app/
    │
    ├── main.py
    ├── db.py
    │
    ├── routers/
    ├── services/
    ├── repositories/
    ├── schemas/
    ├── models/
    └── core/
```

Create these folders:

```bash
mkdir app/routers
mkdir app/services
mkdir app/repositories
mkdir app/schemas
mkdir app/models
mkdir app/core
```

**Purpose of each folder:**

| Folder | Responsibility |
|---|---|
| `routers` | Defines API endpoints |
| `services` | Contains business logic |
| `repositories` | Handles database operations |
| `schemas` | Defines request and response validation using Pydantic |
| `models` | Defines database tables using SQLAlchemy |
| `core` | Contains application configuration and common settings |
| `db.py` | Handles database connection and sessions |
| `main.py` | Application entry point |

## 10. Configure Database Connection – db.py

Create `db.py` inside the `app` folder.

The database setup involves four important components:

**DB_URL → DB_ENGINE → SESSION → BASE**

### Step 1: Define the Database URL

The database URL tells SQLAlchemy which database to connect to.

For SQLite:

```python
DATABASE_URL = "sqlite:///./test.db"
```

Here, `test.db` is the SQLite database file.

### Step 2: Create the Database Engine

```python
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)
```

The engine manages the connection between the application and the database.

### Step 3: Create a Session

```python
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)
```

A session is used to perform database operations such as INSERT, UPDATE, DELETE and SELECT.

### Step 4: Create a Base Class

```python
Base = declarative_base()
```

All SQLAlchemy database models inherit from this Base class.

### Complete db.py

```python
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

DATABASE_URL = "sqlite:///./test.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

## 11. Create Database Models

Models represent database tables.

Create the following files inside `app/models/`:

```text
models/
│
├── expense.py
└── user.py
```

### expense.py

```python
from sqlalchemy import Column, Integer, String
from app.db import Base

class Expense(Base):
    __tablename__ = "expenses"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    amount = Column(Integer, nullable=False)
```

### user.py

```python
from sqlalchemy import Column, Integer, String
from app.db import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False)
```

**Important concepts:**

- `__tablename__` defines the database table name.
- `Column` defines a table column.
- `primary_key=True` identifies the primary key.
- `nullable=False` means the column cannot contain NULL values.
- `unique=True` ensures that the value is unique.

## 12. Register Models and Create Database Tables

Now import the models into `main.py`.

This is an important step because SQLAlchemy needs to know about the models before creating their tables.

```python
from fastapi import FastAPI

from app.db import engine, Base

# Import models to register them with Base metadata
from app.models.expense import Expense
from app.models.user import User

app = FastAPI()

# Create database tables
Base.metadata.create_all(bind=engine)


@app.get("/")
def root():
    return {
        "message": "Hello from FastAPI!"
    }
```

### What happens when the application runs?

1. FastAPI imports `main.py`.
2. Database engine and Base are imported.
3. Expense and User models are imported.
4. SQLAlchemy registers the models with Base metadata.
5. `Base.metadata.create_all(bind=engine)` checks for the corresponding tables.
6. If the tables do not exist, SQLAlchemy creates them.

Run the application again:

```bash
uvicorn app.main:app --reload
```

A SQLite database file named `test.db` should now be created in the project root directory, containing:

- `expenses`
- `users`

**Note:** `create_all()` creates missing tables but does not automatically update existing tables when model definitions change. For schema changes in an actual application, consider using Alembic migrations.

---

# Part 3: API Endpoint Development Using a Layered Architecture

## 13. Understanding the API Development Structure

Now that the database connection and table creation are complete, the next step is to develop API endpoints.

Instead of writing all the API logic inside `main.py`, we separate responsibilities into different folders.

We will create an Expense API with the following operations:

| HTTP Method | Endpoint | Purpose |
|---|---|---|
| POST | `/expenses/` | Create an expense |
| GET | `/expenses/` | Get all expenses |
| GET | `/expenses/{expense_id}` | Get an expense by ID |
| PUT | `/expenses/{expense_id}` | Update an expense |
| DELETE | `/expenses/{expense_id}` | Delete an expense |

### API Request Flow

```text
Client Request
      |
      v
   Router
      |
      v
   Schema
      |
      v
   Service
      |
      v
 Repository
      |
      v
  Database
```

### Responsibilities of Each Layer

| Layer | Responsibility |
|---|---|
| Router | Receives HTTP requests and defines endpoints |
| Schema | Validates request data and structures responses |
| Service | Handles business logic |
| Repository | Performs database queries and operations |
| Model | Represents database tables |

## 14. Create Pydantic Schemas – schemas/expense.py

Schemas define the structure of incoming request data and outgoing response data.

Create:

```text
app/schemas/expense.py
```

Add:

```python
from pydantic import BaseModel, ConfigDict


class ExpenseCreate(BaseModel):
    title: str
    amount: int


class ExpenseUpdate(BaseModel):
    title: str
    amount: int


class ExpenseResponse(BaseModel):
    id: int
    title: str
    amount: int

    model_config = ConfigDict(from_attributes=True)
```

### Understanding the schemas

- `ExpenseCreate` – Defines the data required to create an expense.
- `ExpenseUpdate` – Defines the data required to update an expense.
- `ExpenseResponse` – Defines the structure of the API response.

`from_attributes=True` allows Pydantic to read values directly from SQLAlchemy model objects.

Unlike the SQLAlchemy model, Pydantic schemas do not create database tables. They validate and structure API data.

## 15. Create Repository – repositories/expense.py

The repository layer communicates directly with the database.

Create:

```text
app/repositories/expense.py
```

Add:

```python
from sqlalchemy.orm import Session
from app.models.expense import Expense


def create_expense(db: Session, expense_data):

    new_expense = Expense(
        title=expense_data.title,
        amount=expense_data.amount
    )

    db.add(new_expense)
    db.commit()
    db.refresh(new_expense)

    return new_expense


def get_all_expenses(db: Session):

    return db.query(Expense).all()


def get_expense_by_id(db: Session, expense_id: int):

    return db.query(Expense).filter(
        Expense.id == expense_id
    ).first()


def update_expense(db: Session, expense, expense_data):

    expense.title = expense_data.title
    expense.amount = expense_data.amount

    db.commit()
    db.refresh(expense)

    return expense


def delete_expense(db: Session, expense):

    db.delete(expense)
    db.commit()

    return expense
```

### Repository responsibilities

- Insert records into the database.
- Fetch records from the database.
- Update existing records.
- Delete records.

The repository focuses on database operations rather than business rules.

## 16. Create Service – services/expense.py

The service layer contains the application's business logic.

Create:

```text
app/services/expense.py
```

Add:

```python
from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.repositories import expense as expense_repository


def create_expense(db: Session, expense_data):

    return expense_repository.create_expense(
        db,
        expense_data
    )


def get_all_expenses(db: Session):

    return expense_repository.get_all_expenses(db)


def get_expense_by_id(db: Session, expense_id: int):

    expense = expense_repository.get_expense_by_id(
        db,
        expense_id
    )

    if not expense:
        raise HTTPException(
            status_code=404,
            detail="Expense not found"
        )

    return expense


def update_expense(db: Session, expense_id: int, expense_data):

    expense = get_expense_by_id(db, expense_id)

    return expense_repository.update_expense(
        db,
        expense,
        expense_data
    )


def delete_expense(db: Session, expense_id: int):

    expense = get_expense_by_id(db, expense_id)

    expense_repository.delete_expense(db, expense)

    return {"message": "Expense deleted successfully"}
```

### Service responsibilities

- Execute business rules.
- Perform application-level validations.
- Handle business-related exceptions.
- Call repository functions.
- Coordinate multiple database operations when required.

For example, checking whether an expense exists before updating or deleting it is handled in the service layer.

## 17. Create API Router – routers/expense.py

The router defines the API endpoints and connects incoming requests to the service layer.

Create:

```text
app/routers/expense.py
```

Add:

```python
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db import get_db
from app.schemas.expense import (
    ExpenseCreate,
    ExpenseUpdate,
    ExpenseResponse
)
from app.services import expense as expense_service


router = APIRouter(
    prefix="/expenses",
    tags=["Expenses"]
)


@router.post("/", response_model=ExpenseResponse)
def create_expense(
    expense_data: ExpenseCreate,
    db: Session = Depends(get_db)
):

    return expense_service.create_expense(
        db,
        expense_data
    )


@router.get("/", response_model=list[ExpenseResponse])
def get_all_expenses(db: Session = Depends(get_db)):

    return expense_service.get_all_expenses(db)


@router.get("/{expense_id}", response_model=ExpenseResponse)
def get_expense_by_id(
    expense_id: int,
    db: Session = Depends(get_db)
):

    return expense_service.get_expense_by_id(
        db,
        expense_id
    )


@router.put("/{expense_id}", response_model=ExpenseResponse)
def update_expense(
    expense_id: int,
    expense_data: ExpenseUpdate,
    db: Session = Depends(get_db)
):

    return expense_service.update_expense(
        db,
        expense_id,
        expense_data
    )


@router.delete("/{expense_id}")
def delete_expense(
    expense_id: int,
    db: Session = Depends(get_db)
):

    return expense_service.delete_expense(
        db,
        expense_id
    )
```

### Understanding the router

- `APIRouter()` groups related API endpoints.
- `prefix="/expenses"` adds `/expenses` to all routes in this router.
- `tags=["Expenses"]` groups endpoints under Expenses in Swagger documentation.
- `@router.post()` defines a POST endpoint.
- `@router.get()` defines a GET endpoint.
- `@router.put()` defines a PUT endpoint.
- `@router.delete()` defines a DELETE endpoint.
- `Depends(get_db)` injects a database session into the endpoint.
- `response_model` defines the expected response structure.

## 18. Register the Router in main.py

Now connect the Expense router to the main FastAPI application.

Update `app/main.py`:

```python
from fastapi import FastAPI

from app.db import engine, Base

# Import models to register them with Base metadata
from app.models.expense import Expense
from app.models.user import User

# Import routers
from app.routers import expense

app = FastAPI()

# Create database tables
Base.metadata.create_all(bind=engine)

# Register API routers
app.include_router(expense.router)


@app.get("/")
def root():
    return {
        "message": "Hello from FastAPI!"
    }
```

### What does include_router() do?

```python
app.include_router(expense.router)
```

It connects all endpoints defined inside `routers/expense.py` to the main FastAPI application.

Without registering the router, the endpoints inside that router will not be available through the application.

## 19. Run and Test the API

Start the application from the project root:

```bash
uvicorn app.main:app --reload
```

Open Swagger documentation:

```text
http://127.0.0.1:8000/docs
```

You should now see the Expenses section containing the five API endpoints.

### Test 1: Create an Expense

Select:

```text
POST /expenses/
```

Click **Try it out** and provide:

```json
{
    "title": "Groceries",
    "amount": 1500
}
```

Expected response:

```json
{
    "id": 1,
    "title": "Groceries",
    "amount": 1500
}
```

### Test 2: Get All Expenses

Select:

```text
GET /expenses/
```

Expected response:

```json
[
    {
        "id": 1,
        "title": "Groceries",
        "amount": 1500
    }
]
```

### Test 3: Get Expense by ID

Select:

```text
GET /expenses/1
```

This returns the expense with ID 1.

If the expense does not exist, the service returns a 404 error.

### Test 4: Update an Expense

Select:

```text
PUT /expenses/1
```

Provide:

```json
{
    "title": "Monthly Groceries",
    "amount": 2000
}
```

This updates the existing expense.

### Test 5: Delete an Expense

Select:

```text
DELETE /expenses/1
```

This deletes the expense with ID 1.

---

# Final Project Structure

After completing the database and API implementation, your project should look like this:

```text
fastapi-project/
│
├── myvenv/
│
├── test.db
│
├── requirements.txt
│
└── app/
    │
    ├── main.py
    ├── db.py
    │
    ├── routers/
    │   └── expense.py
    │
    ├── services/
    │   └── expense.py
    │
    ├── repositories/
    │   └── expense.py
    │
    ├── schemas/
    │   └── expense.py
    │
    ├── models/
    │   ├── expense.py
    │   └── user.py
    │
    └── core/
```

# Application Execution Flow

```text
                    Client Request
                          |
                          v
                   FastAPI Application
                       (main.py)
                          |
                          v
                       Router
                  (routers/expense.py)
                          |
                          v
                       Schema
                  (schemas/expense.py)
                          |
                          v
                       Service
                  (services/expense.py)
                          |
                          v
                     Repository
                (repositories/expense.py)
                          |
                          v
                    Database Session
                        (db.py)
                          |
                          v
                   SQLAlchemy Engine
                          |
                          v
                    SQLite Database
                       (test.db)
```

# Useful Commands Reference

| Command | Purpose |
|---|---|
| `python3 -m venv myvenv` | Create virtual environment |
| `source myvenv/bin/activate` | Activate environment (macOS/Linux) |
| `deactivate` | Deactivate environment |
| `python -m pip install -r requirements.txt` | Install dependencies |
| `python -m pip list` | List installed packages |
| `uvicorn app.main:app --reload` | Start FastAPI server |
| `python -m pip freeze > requirements.txt` | Save installed dependencies |

# Future Learning Topics

- SQLAlchemy relationships
- Pydantic validation
- FastAPI dependency injection
- Authentication and authorization
- Password hashing
- JWT authentication
- Middleware
- Exception handling
- Alembic database migrations
- PostgreSQL integration
- Async database operations

**End Goal:** Build a modular FastAPI application with a properly configured virtual environment, organized project structure, database connectivity, SQLAlchemy models, automatically created SQLite tables, and REST API endpoints using routers, services, repositories, and schemas.

---

**Important learning notes:**

- This example uses synchronous SQLAlchemy.
- The `User` model is created in the database, but User API endpoints have not yet been implemented.
- The Expense API demonstrates CRUD operations.
- Password hashing and authentication should be implemented before using a User API in a real application.
- `Base.metadata.create_all()` is suitable for initial learning; use Alembic for production database schema migrations.