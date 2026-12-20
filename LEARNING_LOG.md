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

---

## Day 2 & Session 2 — 2026-12-19 (Pydantic v2 Schemas, Area & Status Services, CRUD & Workflow API)

### 1. What I Completed
- **Pydantic v2 Schemas (`app/schemas.py`, Feature F1 & F6):**
  - Created `ListingCreate`, `ListingUpdate`, `ListingStatusUpdate`, `ListingPublic`, and `ListingListResponse`.
  - Added `normalize_state()` (using `STATE_LOOKUP`) and phone normalization (stripping spaces and optional `+91`, checking 10 digits starting with `6`, `7`, `8`, or `9`).
  - Added `mask_phone()` and `ListingPublic.from_listing()` to compute `price_per_sqft` (rounded to 2 decimals) and expose `owner_phone_masked` (`******0001`) instead of the full phone number.
- **Area Conversion Service (`app/services/area.py`, Feature F4):**
  - Created `AREA_TO_SQFT` dictionary and `convert_to_sqft()` supporting all 6 units (`sq_ft`, `sq_m`, `acre`, `hectare`, `guntha`, `cent`) with the exact project conversion factors, and verified all 6 conversions.
- **Status Workflow Service (`app/services/status.py`, Feature F5):**
  - Created `ALLOWED_TRANSITIONS` dictionary (`draft -> submitted`, `submitted -> verified/rejected`, `rejected -> draft`), custom exception `InvalidStatusTransitionError`, and `validate_status_transition()`.
- **Listings Router & App Wiring (`app/routers/listings.py`, `app/main.py`, Feature F2, F4, F5):**
  - Wired `Base.metadata.create_all(bind=engine)` and `listings` router into `app/main.py`.
  - Implemented `POST /listings` (`201 Created`), `GET /listings/{listing_id}` (`200` / `404`), `PATCH /listings/{listing_id}` (`200` / `404` / `409` / `422` with automatic `area_sqft` recalculation), `DELETE /listings/{listing_id}` (soft delete returning `204 No Content`), and `POST /listings/{listing_id}/status` (`200` / `404` / `409`).
  - Created a shared helper `get_active_listing_or_404()` to avoid repeating `404` / `is_deleted` checks across endpoints.
  - Committed and pushed incremental updates (`66a91d4`, `578d165`, `5d708be`, `99023d2`).

---

### 2. What I Learned
- **SQLAlchemy Model vs Pydantic Schema:**
  - `Listing` in `models.py` defines how rows are stored in SQLite, while schemas in `schemas.py` validate incoming JSON and control outgoing JSON so internal/private fields (`owner_phone`, `is_deleted`) never leak.
- **Phone Masking & Computed Fields:**
  - Putting `mask_phone()` (`"******" + phone[-4:]`) and `price_per_sqft` inside `ListingPublic.from_listing()` ensures every API response follows the same formatting and privacy rules.
- **Clean Lookup Dictionaries & Custom Exceptions:**
  - Using `AREA_TO_SQFT` and `ALLOWED_TRANSITIONS` dictionaries keeps conversion factors and workflow rules in one place instead of scattering `if/elif` chains.
  - Using `set()` (not `{}`) for `ListingStatus.VERIFIED` creates an empty set because `{}` creates an empty dictionary in Python.
- **FastAPI Request Lifecycle & Dependency Injection:**
  - Learned the full `POST /listings` flow: `Client -> FastAPI Router -> Pydantic Validation -> Depends(get_db) -> Area Service -> SQLAlchemy (db.add, db.commit, db.refresh) -> ListingPublic -> JSON Response -> db.close()`.
- **HTTP Status Codes & Partial Updates (`PATCH`):**
  - `201 Created` on POST, `204 No Content` on DELETE, `404 Not Found` for missing or soft-deleted records, `409 Conflict` for disallowed edits or status transitions, and `422` for Pydantic validation errors.
  - `payload.model_dump(exclude_unset=True)` with `setattr()` updates only the fields sent in a `PATCH` request.

---

### 3. Problems I Encountered & How I Fixed Them
1. **Unreachable validator line in `app/schemas.py` (`ListingUpdate.validate_phone`):**
   - Initially indented `return normalize_phonr(value)` inside `if value is None:` right after `return None`, which prevented phone validation on `PATCH` requests. Fixed the indentation and verified that invalid phone numbers on `ListingUpdate` are rejected.
2. **Accidental unused import & typo in `app/schemas.py`:**
   - Editor auto-inserted `from turtle import title` and `normalize_phonr` was misspelled (still noted for cleanup alongside `"owneer_phone msuty..."`).
3. **ImportError in `app/routers/listings.py`:**
   - Wrote `from app.services import convert_to_sqft`, stopping at the `app/services` folder instead of the `area.py` module. Fixed to `from app.services.area import convert_to_sqft`.
4. **Missing soft-delete check in `get_listing`:**
   - Initially checked `if not listing:` without checking `listing.is_deleted`. Updated to `get_active_listing_or_404()` checking `if listing is None or listing.is_deleted:`.

---

### 4. How I Used AI for Learning (Honest Disclosure)
- Learned Pydantic v2 (`BaseModel`, `ConfigDict`, `Field`, `@field_validator`), `APIRouter`, `Depends(get_db)`, `HTTPException`, `model_dump(exclude_unset=True)`, and HTTP status codes step by step with my AI mentor.
- Wrote `app/schemas.py`, `app/services/area.py`, `app/services/status.py`, and the initial `app/routers/listings.py` routes myself, and asked the AI to review and debug errors (`ImportError` and indentation) as well as complete the `PATCH`, `DELETE`, and `POST /status` endpoints in `app/routers/listings.py` after explaining how each line works.
- Tested endpoints against SQLite and verified `GET /health`, `POST /listings`, `GET /listings/{id}`, `PATCH`, `DELETE`, and status transitions.

---

### 5. Next Steps
- Implement **Feature F3**: Search, filtering, sorting, and pagination on `GET /listings`.
- Implement **Feature F7**: `sample_listings.csv` and `scripts/import_csv.py` with `import_errors.csv`.
- Implement **Feature F8 & F9**: 15+ `pytest` tests on a separate test DB, logging, consistent JSON error handling, `.env.example`, `README.md`, and `WALKTHROUGH.md`.

---

## Day 3 & Session 3 — 2026-12-20 (Search, Filtering, Sorting & Pagination)

### 1. What I Completed
- **Search, Filter, Sort & Pagination Endpoint (`app/routers/listings.py`, Feature F3):**
  - Added `SORT_OPTIONS` dictionary mapping `"price_asc"`, `"price_desc"`, `"newest"`, and `"area_desc"` to SQLAlchemy `order_by` expressions.
  - Implemented `GET /listings` (`list_listings`) supporting optional filters: `state`, `district`, `property_type`, `status` (via `status_filter` with `Query(alias="status")`), `min_price`, `max_price`, `min_area_sqft`, `max_area_sqft`, and `q` (searching `title` and `locality`).
  - Excluded soft-deleted rows using `Listing.is_deleted.is_(False)` and added pagination with `limit` (default `20`, max `50`) and `offset` (default `0`), returning `ListingListResponse` (`total`, `limit`, `offset`, `items`).
  - Verified all 12 query parameters in FastAPI OpenAPI and committed/pushed (`898b472`).

---

### 2. What I Learned
- **Path vs Query Parameters & `Query(...)` Validation:**
  - Query parameters after `?` let users filter, sort, and paginate `GET /listings`, and `Query(default=20, ge=1, le=50)` lets FastAPI automatically reject requests exceeding `50` items with `422` to protect memory and database performance.
- **SQLAlchemy 2 Dynamic Filtering (`select`, `func.count`, `ilike`, `or_`):**
  - Building a `filters` list and unpacking it with `.where(*filters)` cleanly combines optional filters without writing nested `if/else` queries.
  - Counting matching rows separately with `select(func.count()).select_from(Listing).where(*filters)` gives the true `total` before applying `.limit()` and `.offset()`.
  - Using `Literal[...]` restricts `sort` to valid options and `Query(alias="status")` avoids shadowing FastAPI's `status` module.

---

### 3. Problems I Encountered & How I Fixed Them
- Initially wasn't sure how to test all the query filters and pagination parameters. Learned how to test them both interactively via Swagger UI (`/docs`) and directly via query-string URLs (`?state=karnataka&sort=price_asc`, `?limit=51` for `422`).

---

### 4. How I Used AI for Learning (Honest Disclosure)
- Asked my AI mentor to explain `select()`, `func.count()`, `ilike`, `or_`, `Literal`, `limit`/`offset`, and `Query(alias="status")` step by step, wrote `list_listings` in `app/routers/listings.py` myself, and had the AI verify the OpenAPI parameters and update this learning log entry.

---

### 5. Next Steps
- Implement **Feature F7**: `sample_listings.csv` and `scripts/import_csv.py` with `import_errors.csv`.
- Implement **Feature F8 & F9**: 15+ `pytest` tests on a separate test DB, logging, consistent JSON error handling, `.env.example`, `README.md`, and `WALKTHROUGH.md`.

---

## Day 3 & Session 4 — 2026-12-20 (CSV Importer, Automated Testing & Final Documentation)

### 1. What I Completed
- **Bulk CSV Import Tool (`sample_listings.csv`, `scripts/import_csv.py`, Feature F7):**
  - Created `sample_listings.csv` with 30 made-up property records (24 valid rows across all property types/units + 6 deliberately invalid rows).
  - Built `scripts/import_csv.py` to validate rows with `ListingCreate`, insert valid rows into SQLite, continue past bad rows, write `import_errors.csv`, and log the summary (`24 imported, 6 failed`).
- **Automated Test Suite (`tests/conftest.py`, `tests/test_listings.py`, Feature F8):**
  - Installed `pytest==9.2.0` and `httpx==0.29.0` and pinned them in `requirements.txt`.
  - Built `tests/conftest.py` using `tmp_path` and `app.dependency_overrides[get_db]` so every test runs on a clean, isolated temporary SQLite database.
  - Wrote 22 passing tests covering health check, create/phone masking, validation errors, all 6 area conversions, `PATCH` recalculation & `409`, soft delete & `404`, all 4 allowed and disallowed status transitions, filters/sorting/pagination, CSV import, and JSON error formatting.
- **Logging, Error Formatting, Config & Docs (Feature F9):**
  - Added `LOG_LEVEL` to `app/config.py`, created `.env.example`, and added Python `logging` + consistent JSON error handlers (`{"error": {"code", "message", "details"}}`) in `app/main.py`.
  - Fixed minor typos in `app/schemas.py` (`normalize_phone` and error message).
  - Completed `README.md` (setup in 5 commands, tests, CSV import, `curl` examples) and `WALKTHROUGH.md` (line-by-line explanation of every file).

---

### 2. What I Learned
- **Resilient CSV Importing:**
  - Converting empty CSV cells `""` to `None` before Pydantic validation and using `try ... except ValidationError` with `continue` lets bulk imports save valid rows and report all errors together in `import_errors.csv`.
- **Logging vs `print()`:**
  - Python's `logging` module adds timestamps, log levels (`INFO`, `WARNING`, `EXCEPTION`), and configurable verbosity without editing code.
- **Automated Testing & Fixtures:**
  - `pytest` fixtures set up and tear down a fresh test DB per test, and `app.dependency_overrides[get_db]` swaps the database dependency cleanly without changing production code.
- **Uniform API Error Handling:**
  - Registering `@app.exception_handler` in `app/main.py` ensures `404`, `409`, `422`, and `500` responses always return the same predictable JSON structure without leaking internal tracebacks.

---

### 3. Problems I Encountered & How I Fixed Them
1. **`ModuleNotFoundError: No module named 'app'` when running `pytest` directly:**
   - Running plain `pytest -v` failed while `python -m pytest -v` worked, and initially placed `sys.path.insert` *below* `from app.database import ...` in `tests/conftest.py`. Moved `PROJECT_ROOT` / `sys.path.insert` above the `app.*` imports, after which `pytest -v` passed all 22 tests.
2. **Generated files (`import_errors.csv`, `.pytest_cache/`) showing in `git status`:**
   - Added both to `.gitignore` so temporary test/import artifacts are not committed.

---

### 4. How I Used AI for Learning (Honest Disclosure)
- Used my AI mentor to learn CSV error handling, `pytest` fixtures, `dependency_overrides`, `@pytest.mark.parametrize`, `logging`, and FastAPI exception handlers.
- Asked the AI to generate `sample_listings.csv`, complete the final Polish/Error handlers (`Step 18A`), draft `README.md` and `WALKTHROUGH.md` after reviewing my exact files, and update this `LEARNING_LOG.md`, while I verified every test (`pytest -v` → 22 passed) and reviewed the line-by-line explanations to prepare for the live walkthrough.



