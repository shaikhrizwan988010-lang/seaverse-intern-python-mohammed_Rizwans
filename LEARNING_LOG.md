# Learning Log – Zameen IQ Listings Service

This log tracks what I built, what I learned, what problems I ran into, and how I used AI as a learning mentor while working on the **Seaverse Python Developer Intern** project.

---

## Day 1 & Session 1 — 2026-12-16 (Setup, Git, Database & Core Data Model)

### 1. What I Completed
- **Python Environment & Packages:**
  - Created and activated a project virtual environment (`.venv/`) inside `/Users/rizzu_skh/Desktop/ZameenIQ` using Python `3.15.3`.
  - Installed `fastapi==0.168.1`, `uvicorn==0.57.0`, `sqlalchemy==2.1.10`, and `python-dotenv==1.2.4` via `pip` and pinned them in `requirements.txt`.
- **FastAPI Starter & Health Endpoint:**
  - Created `app/__init__.py` and `app/main.py` with a FastAPI instance and the `GET /health` endpoint returning `{"status": "ok"}`.
- **Git & GitHub Setup:**
  - Initialized a local Git repository, connected it to my private GitHub repository (`seaverse-intern-python-mohammed_Rizwans`), created a root `.gitignore`, and pushed small incremental commits (`2c3442e`, `030c805`, `0806d5f`, `636ffc9`).
- **Configuration & SQLite Database Setup (Feature F1):**
  - Created `app/config.py` using `os` and `python-dotenv` (`load_dotenv()`) to read `DATABASE_URL` with fallback default `"sqlite:///./zameen.db"`.
  - Created `app/database.py` with SQLAlchemy 2 `create_engine`, `sessionmaker` (`SessionLocal`), `DeclarativeBase` (`Base`), and the `get_db()` generator dependency (`yield db` inside `try...finally: db.close()`).
- **SQLAlchemy Listing Model & Enums (Feature F1):**
  - Created `app/models.py` with three `StrEnum` classes (`PropertyType`, `AreaUnit`, `ListingStatus`), helper functions (`enum_values`, `utc_now`), and the `Listing` model (`__tablename__ = "listings"`) containing all 17 required columns from Section 3.1 of the brief.
  - Verified table creation in an in-memory SQLite database (`17` columns created cleanly).
- **Indian States & Union Territories Data:**
  - Created `app/data/states.py` with `VALID_STATES` (a tuple of all 28 Indian states and 8 union territories = 36 total) and `STATE_LOOKUP` (a lowercase-to-official-name dictionary), and verified `len(VALID_STATES) == 36` and case-insensitive lookup.

---

### 2. What I Learned
- **Virtual Environments & `requirements.txt`:**
  - A virtual environment (`.venv/`) keeps project packages isolated so different Python projects do not clash. We never commit `.venv/` to Git; instead, `requirements.txt` records the exact package versions so anyone can recreate the environment with `pip install -r requirements.txt`.
- **HTTP, FastAPI & Uvicorn:**
  - HTTP `GET` requests fetch data, FastAPI maps URL paths like `/health` to Python functions via decorators (`@app.get('/health')`), converts returned Python dictionaries into JSON, and Uvicorn is the web server that runs `app.main:app`.
- **Git Workflow & `.gitignore`:**
  - Always create `.gitignore` *before* staging files so temporary cache folders (`__pycache__/`), `.venv/`, `.env`, and `*.db` files are ignored. Learned how `git rm -r --cached` untracks files from Git without deleting them locally, and why small commits with descriptive messages matter.
- **Environment Configuration (`app/config.py`):**
  - Reading `DATABASE_URL` with `os.getenv` and `load_dotenv()` avoids hardcoding database paths inside code.
- **Database Engine, Sessions & `yield` (`app/database.py`):**
  - `engine` is the connection bridge to SQLite (`check_same_thread=False` is needed because FastAPI handles requests across threads), `SessionLocal` creates one session per request, and `get_db()` uses `yield` instead of `return` so `finally: db.close()` always runs after FastAPI finishes sending the response.
- **SQLAlchemy 2 Models, `StrEnum`, Money & Soft Deletes (`app/models.py`):**
  - `StrEnum` restricts `property_type`, `area_unit`, and `status` to fixed valid string choices.
  - Storing `price_inr` as `Integer` (whole rupees) avoids floating-point rounding errors.
  - Storing pre-computed `area_sqft` alongside `area_value` and `area_unit` enables fast SQLite filtering and sorting across different Indian land units.
  - `is_deleted` implements **soft delete** so deleted listings stay hidden from public endpoints while preserving database records.
- **Reference Data (`app/data/states.py`):**
  - Storing `VALID_STATES` as a `tuple` prevents accidental modification at runtime, and building `STATE_LOOKUP` enables case-insensitive validation and canonical capitalization.

---

### 3. Problems I Encountered & How I Fixed Them
1. **Duplicate virtual environments (`env/` and `.venv/`):**
   - Initially created both `env/` and `.venv/`. Removed the extra `env/` folder and kept only `.venv/` to avoid package confusion.
2. **Committed `__pycache__/` in first commit (`2c3442e`):**
   - Forgot to create `.gitignore` before running `git add .`, which tracked `app/__pycache__/main.cpython-315.pyc`. Fixed it using `git rm -r --cached app/__pycache__`.
3. **Edited `.venv/.gitignore` instead of root `.gitignore`:**
   - Accidentally wrote ignore rules into `.venv/.gitignore` (replacing the `*` that Python puts there), which caused `git status` to show `.venv/` as untracked. Fixed by restoring `*` in `.venv/.gitignore` and creating `.gitignore` in the project root.
4. **Unused imports in `app/database.py`:**
   - Initially imported `engine` and `declarative_base` while defining `engine = create_engine(...)` and using `DeclarativeBase`. Removed both unused imports after code review.
5. **Column mismatch in `app/models.py`:**
   - My first version of `Listing` had 19 columns (`description`, `address`, `city`, `pincode` as `nullable=False`) instead of `district` and `locality`. Compared against Section 3.1 of the project brief, removed the 4 extra columns, adjusted `title` to `String(120)`, and added `district` and `locality` to match all 17 required columns.
6. **Lookup error in `app/data/states.py`:**
   - Initially created `VALID_STATES` without `STATE_LOOKUP`, causing an `ImportError` during testing. Converted `VALID_STATES` to a `tuple` and added the `STATE_LOOKUP` dictionary.

---

### 4. How I Used AI for Learning (Honest Disclosure)
- I used an AI coding mentor to learn Python and backend concepts step by step from beginner level (virtual environments, `pip`, Git, FastAPI, SQLAlchemy 2, `yield`, `StrEnum`, and soft deletes).
- I wrote the project files (`app/main.py`, `app/config.py`, `app/database.py`, `app/models.py`, `app/data/states.py`, `requirements.txt`, `.gitignore`) step by step, had the AI review my code to spot issues (like `.venv/.gitignore` and the `Listing` column mismatch), and verified imports and database table creation myself in the terminal.
- For this `LEARNING_LOG.md`, I asked the AI to help organize a detailed summary of today's completed steps, concepts, and issues based on my actual files and Git commits.

---

### 5. Next Steps
- Complete **Pydantic v2** schemas in `app/schemas.py` (`ListingCreate`, `ListingUpdate`, `ListingPublic` with `owner_phone` validation/masking and `price_per_sqft`).
- Build area conversion (`app/services/area.py`) and status transition rules (`app/services/status.py`).
- Build CRUD, search/filter/sort/pagination, and status endpoints (`app/routers/listings.py`).
