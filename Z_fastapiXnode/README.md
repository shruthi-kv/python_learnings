# FastAPI Application – Setup from Scratch

This document explains how to create a FastAPI application from scratch, configure a virtual environment, install dependencies, organize the project structure, and connect a SQLite database using SQLAlchemy.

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

Additional database dependencies can be added when required. For SQLite with SQLAlchemy's synchronous engine, no additional database driver is needed.

**What are these packages?**

- `fastapi` – Framework used to build APIs.
- `uvicorn` – ASGI server used to run the FastAPI application.
- `sqlalchemy` – ORM used to interact with databases using Python objects.

## 6. Install Dependencies

Make sure:
- You are inside the project root directory.
- The virtual environment is activated.
- `requirements.txt` exists.

Run:

```bash
python -m pip install -r requirements.txt
```

This installs all packages listed in `requirements.txt` into the active virtual environment.

To verify installed packages:

```bash
python -m pip list
```

**Note:** If your IDE displays unresolved import warnings before installing dependencies, they should disappear once you select the correct virtual environment/interpreter and install the packages.

## 7. Create the First FastAPI Application

Open `app/main.py` and add the following code:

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
| routers | Defines API endpoints |
| services | Contains business logic |
| repositories | Handles database operations |
| schemas | Defines request and response validation using Pydantic |
| models | Defines database tables using SQLAlchemy |
| core | Contains application configuration and common settings |
| db.py | Handles database connection and sessions |
| main.py | Application entry point |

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

Update `app/main.py`:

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

<escape>🎉</escape> A SQLite database file named `test.db` should now be created in the project root directory, containing the following tables:

- expenses
- users

**Note:** `create_all()` creates missing tables but does not automatically update existing tables when model definitions change. For schema changes in an actual application, consider using Alembic migrations.

---

# Final Project Structure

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
    │
    ├── services/
    │
    ├── repositories/
    │
    ├── schemas/
    │
    ├── models/
    │   ├── expense.py
    │   └── user.py
    │
    └── core/
```

# Application Execution Flow

```text
User Request
     |
     v
FastAPI Application (main.py)
     |
     v
Router
     |
     v
Service Layer
     |
     v
Repository Layer
     |
     v
Database Session
     |
     v
SQLAlchemy Engine
     |
     v
SQLite Database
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

**End Goal:** Build a modular FastAPI application with a properly configured virtual environment, organized project structure, database connection, SQLAlchemy models, and automatically created SQLite tables.