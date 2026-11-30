<div align="center">

# 💸 Personal Expense Tracker API

**A REST API for tracking personal expenses by category, with JWT authentication.**

![Python](https://img.shields.io/badge/Python-3.13+-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-REST%20API-009688?logo=fastapi&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?logo=postgresql&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)
![Status](https://img.shields.io/badge/status-in%20development-orange)

</div>

---

## ✨ Features

| | Feature | Description |
|---|---|---|
| 🔐 | Register & login | Sign up with email + password (bcrypt-hashed), log in to get a JWT |
| 🎫 | Token auth | All protected routes require a `Bearer` token (60 min default) |
| 💰 | Expenses CRUD | List, get, create, update, delete your expenses |
| 🏷️ | Categories CRUD | List, get, create, rename, delete your categories |
| 👤 | Profile | `GET /users/me` returns the logged-in user |
| 🧱 | Data isolation | Every query is scoped to the authenticated user |
| ✅ | Input validation | Valid email, password ≥ 6 chars, amount > 0, category ownership check |
| 🐳 | Docker ready | One `docker compose up` spins up both the API and PostgreSQL |
| 📖 | Auto docs | Swagger UI at `/docs`, ReDoc at `/redoc` |

---

## 🗺️ How it works

### Big picture

```mermaid
flowchart LR
    U["🧑 Client / Swagger UI"] -->|HTTP + JWT| API["⚡ FastAPI<br/>app/main.py"]
    API --> R["🛣️ Routers<br/>auth · users · expenses · categories"]
    R --> S["📐 Schemas<br/>Pydantic validation"]
    R --> AU["🔑 auth_utils<br/>bcrypt + JWT"]
    R --> M["🗃️ Models<br/>SQLAlchemy ORM"]
    M --> DB[("🐘 PostgreSQL")]

    classDef client fill:#fde68a,stroke:#b45309,color:#000
    classDef app fill:#bbf7d0,stroke:#15803d,color:#000
    classDef logic fill:#bfdbfe,stroke:#1d4ed8,color:#000
    classDef db fill:#fecaca,stroke:#b91c1c,color:#000
    class U client
    class API,R app
    class S,AU,M logic
    class DB db
```

### Request flow (protected route)

```mermaid
flowchart TD
    A["📥 Request with Bearer token"] --> B{"🔑 JWT valid?"}
    B -- No --> X["❌ 401 Unauthorized"]
    B -- Yes --> C{"👤 User in DB?"}
    C -- No --> X
    C -- Yes --> D{"📐 Body valid?"}
    D -- No --> Y["❌ 422 Validation error"]
    D -- Yes --> E{"🧱 Belongs to user?"}
    E -- No --> Z["❌ 404 Not found"]
    E -- Yes --> F["✅ Read / write DB → JSON response"]

    style X fill:#fecaca,stroke:#b91c1c
    style Y fill:#fecaca,stroke:#b91c1c
    style Z fill:#fecaca,stroke:#b91c1c
    style F fill:#bbf7d0,stroke:#15803d
```

### Example: register, log in, create an expense

```mermaid
sequenceDiagram
    actor User as 🧑 User
    participant API as ⚡ FastAPI
    participant Auth as 🔑 auth_utils
    participant DB as 🐘 PostgreSQL

    User->>API: POST /auth/register
    API->>DB: check email unique
    API->>Auth: hash password
    API->>DB: INSERT user
    API-->>User: 201 Created

    User->>API: POST /auth/login
    API->>DB: find user by email
    API->>Auth: verify_password()
    Auth-->>API: ok
    API->>Auth: create_access_token()
    API-->>User: access_token (JWT)

    User->>API: POST /expenses/ (Bearer token)
    API->>Auth: get_current_user()
    Auth->>DB: find user by id in token
    API->>DB: verify category belongs to user
    API->>DB: INSERT expense
    API-->>User: 201 Created + expense JSON
```

### Docker Compose architecture

```mermaid
flowchart LR
    Client["🧑 Client"] -->|":8000"| API["🐳 api container<br/>FastAPI + Uvicorn"]
    API -->|"db:5432"| DB["🐳 db container<br/>postgres:16-alpine"]
    DB --- V["💾 postgres_data<br/>named volume"]

    classDef container fill:#bfdbfe,stroke:#1d4ed8,color:#000
    classDef vol fill:#e9d5ff,stroke:#7c3aed,color:#000
    classDef ext fill:#fde68a,stroke:#b45309,color:#000
    class API,DB container
    class V vol
    class Client ext
```

### Module map

```mermaid
flowchart TD
    main["🚀 app/main.py"] --> routers["🛣️ app/routers/*"]
    main --> models["🗃️ app/models.py"]
    main --> database["🐘 app/database.py"]
    routers --> schemas["📐 app/schemas/*"]
    routers --> auth_utils["🔑 app/auth_utils.py"]
    routers --> models
    routers --> database
    auth_utils --> models
    auth_utils --> database
    models --> database

    classDef entry fill:#fde68a,stroke:#b45309,color:#000
    classDef mod fill:#bfdbfe,stroke:#1d4ed8,color:#000
    classDef core fill:#fecaca,stroke:#b91c1c,color:#000
    class main entry
    class routers,schemas,auth_utils mod
    class models,database core
```

> [!TIP]
> **Key idea:** every database query filters by `current_user.id`, which comes from the JWT. One user can never see or modify another user's data.

---

## 🛠️ Tech stack

| Layer | Tool | Role |
|---|---|---|
| 🌐 Framework | FastAPI | Routes, dependency injection, Swagger docs |
| 🗃️ ORM | SQLAlchemy 2 | `User`, `Category`, `Expense` table mappings |
| 🐘 DB driver | psycopg 3 | PostgreSQL connection |
| 📐 Validation | Pydantic v2 | Request/response schemas with `EmailStr`, `Field` |
| 🔒 Passwords | passlib + bcrypt | Hashing and verification |
| 🎫 Tokens | PyJWT (HS256) | JWT creation and decoding |
| ⚙️ Config | python-dotenv | Loads `.env` at startup |
| 🐳 Containers | Docker + Compose | Multi-service deployment |

### Endpoints

| Method | Path | Auth | Description |
|---|---|---|---|
| POST | `/auth/register` | ❌ | Create a new account |
| POST | `/auth/login` | ❌ | Get a JWT (`username` = email) |
| GET | `/users/me` | ✅ | Current user profile |
| GET | `/expenses/` | ✅ | List all your expenses |
| POST | `/expenses/` | ✅ | Create an expense |
| GET | `/expenses/{id}` | ✅ | Get one expense |
| PUT | `/expenses/{id}` | ✅ | Update an expense |
| DELETE | `/expenses/{id}` | ✅ | Delete an expense |
| GET | `/categories/` | ✅ | List all your categories |
| POST | `/categories/` | ✅ | Create a category |
| GET | `/categories/{id}` | ✅ | Get one category |
| PUT | `/categories/{id}` | ✅ | Rename a category |
| DELETE | `/categories/{id}` | ✅ | Delete a category (blocked if expenses use it) |

---

## 🚀 Getting started

### Option A — Docker (recommended)

> Only Docker is needed. No local Python or PostgreSQL required.

**1. Clone and create `.env`:**

```bash
git clone https://github.com/<your-username>/Personal-Expense-Tracker-API.git
cd Personal-Expense-Tracker-API
```

Create a `.env` file in the project root:

```env
POSTGRES_USER=postgres
POSTGRES_PASSWORD=change-this-password
POSTGRES_DB=ExpenseTracker
SECRET_KEY=change-me-to-a-long-random-string
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
```

> `DATABASE_URL` is set automatically by Compose — no need to add it here.

**2. Start:**

```bash
docker compose up --build
```

**3. Open** http://localhost:8000/docs

**4. Stop:**

```bash
docker compose down            # keeps data
docker compose down -v         # removes data volume too
```

### Option B — Local (uv)

**Requirements:** Python 3.13+, [uv](https://docs.astral.sh/uv/), a running PostgreSQL server.

```bash
uv sync
```

Add `DATABASE_URL` to your `.env`:

```env
DATABASE_URL=postgresql://USER:PASSWORD@localhost:5432/ExpenseTracker
SECRET_KEY=change-me-to-a-long-random-string
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
```

```bash
uv run fastapi dev app/main.py
```

Tables are created automatically on startup.

### Example session

```text
POST /auth/register   {"email": "me@example.com", "password": "secret123"}
→ 201 {"id": 1, "email": "me@example.com"}

POST /auth/login      username=me@example.com&password=secret123
→ 200 {"access_token": "eyJ...", "token_type": "bearer"}

POST /categories/     {"name": "Food"}                      (Bearer token)
→ 201 {"id": 1, "name": "Food"}

POST /expenses/       {"title": "Lunch", "amount": 5.5,
                       "date": "2026-11-08", "category_id": 1}
→ 201 {"id": 1, "title": "Lunch", "amount": 5.5,
       "date": "2026-11-08", "category_id": 1}

GET /expenses/
→ 200 [{"id": 1, "title": "Lunch", ...}]

DELETE /categories/1
→ 400 "Cannot delete category because it is referenced by existing expenses"
```

---

## 📂 Project structure

```text
Personal-Expense-Tracker-API/
├── 🐳 Dockerfile           # Python 3.13-slim, pip install, copy app/
├── 🐳 docker-compose.yml   # api + postgres:16-alpine services
├── 📦 pyproject.toml        # Project metadata & deps (uv)
├── 📦 requirements.txt      # Pinned deps (Docker pip install)
├── ⚙️ .env                  # Secrets & config (git-ignored)
├── 🚫 .dockerignore         # Keeps .git, .venv, .env out of image
└── 📁 app/                  # Python package
    ├── 🚀 main.py           # FastAPI app, table creation, router registration
    ├── 🐘 database.py       # Engine, SessionLocal, get_db dependency
    ├── 🗃️ models.py         # User, Category, Expense (SQLAlchemy)
    ├── 🔑 auth_utils.py     # Password hashing, JWT create/decode, get_current_user
    ├── 🛣️ routers/
    │   ├── 🔐 auth.py       # POST /auth/register, POST /auth/login
    │   ├── 👤 users.py      # GET /users/me
    │   ├── 💰 expenses.py   # Expenses CRUD
    │   └── 🏷️ categories.py # Categories CRUD
    └── 📐 schemas/
        ├── __init__.py      # Re-exports all schemas
        ├── user.py          # UserCreate, UserResponse
        ├── category.py      # CategoryCreate, CategoryUpdate, CategoryResponse
        ├── expense.py       # ExpenseCreate, ExpenseUpdate, ExpenseResponse
        └── token.py         # Token
```

---

## ⚠️ Safety notes & limitations

> [!WARNING]
> - **`SECRET_KEY` and `DATABASE_URL` are required.** The app crashes at startup if they are missing from `.env`.
> - **Never commit `.env`.** It is in `.gitignore` and `.dockerignore`. Rotate any credential that was ever committed.
> - Tables are created with `create_all` — there are **no migrations**. Changing a model won't alter existing tables.
> - No automated tests, rate limiting, or HTTPS configuration are included.
> - Deleting a category is **blocked** while expenses reference it. Deleting a user is not supported.

---

## 🧭 Roadmap

- [x] Register and login with JWT
- [x] Expenses CRUD (scoped per user)
- [x] Categories CRUD with duplicate-name check
- [x] `GET /users/me`
- [x] Input validation and env-based config
- [x] Dockerize with Docker Compose
- [ ] Database migrations (Alembic)
- [ ] Automated tests
- [ ] Filter / sort / paginate expenses
- [ ] Spending summaries per category or month
