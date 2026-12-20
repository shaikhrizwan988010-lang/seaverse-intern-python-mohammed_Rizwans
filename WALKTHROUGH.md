# Code Walkthrough – Zameen IQ Listings Service

This document explains every file I wrote for the **Zameen IQ Listings Service**, which other files use it, and what every line does and why it was written that way.

---

## Starter & Configuration Files

- **`app/__init__.py`**: Marks `app/` as a Python package so modules like `app.models` and `app.schemas` can be imported cleanly.
- **`requirements.txt`**: Lists pinned versions of all required packages (`fastapi`, `uvicorn`, `sqlalchemy`, `python-dotenv`, `pytest`, `httpx`) so anyone can recreate the virtual environment with `pip install -r requirements.txt`.
- **`.env.example`**: Template showing the supported environment variables (`DATABASE_URL` and `LOG_LEVEL`) without storing local secrets in Git.
- **`.gitignore`**: Tells Git not to track `.venv/`, `__pycache__/`, `*.pyc`, `.env`, `*.db`, `.DS_Store`, `import_errors.csv`, and `.pytest_cache/`.
- **`sample_listings.csv`**: Contains 30 made-up property rows (24 valid across all property types and area units, plus 6 deliberately invalid rows) used to test the bulk CSV importer.

---

## `app/config.py`

This file loads configuration settings from environment variables or a `.env` file and provides safe local defaults. `app/database.py` imports `DATABASE_URL`, and `app/main.py` imports `LOG_LEVEL`.

| LINE | CODE | WHAT IT DOES, AND WHY |
| :--- | :--- | :--- |
| 2 | `import os` | Imports Python's built-in `os` module to read environment variables without adding extra dependencies. |
| 4 | `from dotenv import load_dotenv` | Imports `load_dotenv` so settings in a local `.env` file are loaded automatically. |
| 6 | `load_dotenv()` | Reads `.env` if it exists; does nothing safely if missing so the app still runs with defaults. |
| 8–11 | `DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./zameen.db")` | Reads the database connection string from `DATABASE_URL`, defaulting to local SQLite (`zameen.db`). Keeping this in config lets tests or servers swap databases without changing code. |
| 12 | `LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")` | Reads the logging level with `"INFO"` as default so verbosity can be adjusted via environment variables. |

---

## `app/database.py`

This file configures the SQLAlchemy 2 engine, session factory, declarative `Base` class, and the `get_db` dependency used per HTTP request. `app/models.py` inherits from `Base`, `app/main.py` uses `Base` and `engine` to create tables, `app/routers/listings.py` injects `get_db`, and `scripts/import_csv.py` uses `SessionLocal`.

| LINE | CODE | WHAT IT DOES, AND WHY |
| :--- | :--- | :--- |
| 1 | `from sqlalchemy import create_engine` | Imports `create_engine` to open the connection bridge to SQLite. |
| 3 | `from sqlalchemy.orm import sessionmaker, DeclarativeBase` | Imports SQLAlchemy 2's `DeclarativeBase` (for models) and `sessionmaker` (for creating sessions). |
| 4 | `from app.config import DATABASE_URL` | Reads the configured database URL from `app/config.py` instead of hardcoding it here. |
| 7–11 | `engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})` | Creates the database engine. `check_same_thread=False` is needed for SQLite because FastAPI runs regular `def` endpoints in worker threads. |
| 13–15 | `SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)` | Creates a session factory bound to `engine`. `autocommit=False` prevents partial changes from saving automatically before `db.commit()`. |
| 17 | `class Base(DeclarativeBase):` | Creates the parent class for all SQLAlchemy models so SQLAlchemy tracks table schemas. |
| 18 | `pass` | Required placeholder because `Base` needs no extra fields yet. |
| 20 | `def get_db():` | Defines the FastAPI dependency that supplies one fresh database session per request. |
| 21 | `db = SessionLocal()` | Opens a new database session for the incoming request. |
| 22 | `try:` | Ensures cleanup in `finally:` runs even if the endpoint raises an exception. |
| 23 | `yield db` | Pauses and gives `db` to the endpoint instead of `return`, so execution resumes after the response is sent. |
| 24–25 | `finally: db.close()` | Closes the session after the request finishes so database connections never leak. |

---

## `app/models.py`

This file defines our allowed choice enums (`PropertyType`, `AreaUnit`, `ListingStatus`) and the 17-column SQLAlchemy `Listing` database table. `app/schemas.py`, `app/services/area.py`, `app/services/status.py`, `app/routers/listings.py`, `scripts/import_csv.py`, and `tests/` all import from here.

| LINE | CODE | WHAT IT DOES, AND WHY |
| :--- | :--- | :--- |
| 2–3 | `from datetime import datetime, timezone` / `from enum import StrEnum` | Imports UTC timestamp helpers and `StrEnum` so enum members behave directly like strings. |
| 5–13 | `from sqlalchemy import (...)` / `from sqlalchemy.orm import Mapped, mapped_column` | Imports column types and SQLAlchemy 2 typed mapping helpers (`SAEnum` alias avoids clashing with Python's `Enum`). |
| 15 | `from app.database import Base` | Imports `Base` so `Listing` registers as a database table. |
| 19–24 | `class PropertyType(StrEnum): ...` | Restricts `property_type` to the 5 allowed property categories from the specification. |
| 28–34 | `class AreaUnit(StrEnum): ...` | Restricts `area_unit` to the 6 supported measurement units (`sq_ft`, `sq_m`, `acre`, `hectare`, `guntha`, `cent`). |
| 38–42 | `class ListingStatus(StrEnum): ...` | Restricts `status` to `draft`, `submitted`, `verified`, and `rejected`. |
| 46–47 | `def enum_values(enum_class): return [item.value for item in enum_class]` | Returns lowercase `.value` strings so SQLAlchemy stores `"draft"` instead of `"DRAFT"`. |
| 51–52 | `def utc_now(): return datetime.now(timezone.utc)` | Helper function returning the current UTC time whenever rows are created or updated. |
| 56–58 | `class Listing(Base):` / `__tablename__ = "listings"` | Defines the `listings` table in SQLite. |
| 61–65 | `id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)` | Auto-incrementing integer primary key for uniquely identifying each listing. |
| 68–71 | `title: Mapped[str] = mapped_column(String(120), nullable=False)` | Required listing title up to 120 characters. |
| 72–79 | `property_type: Mapped[PropertyType] = mapped_column(SAEnum(...), nullable=False)` | Required enum column storing the lowercase `PropertyType` string (`native_enum=False` keeps SQLite portable). |
| 81–89 | `state: Mapped[str]` / `district: Mapped[str]` | Required location text columns (`String(80)` and `String(60)`). |
| 91–100 | `locality: Mapped[str \| None]` / `survey_number: Mapped[str \| None]` | Optional (`nullable=True`) village/area and land record reference columns. |
| 103–120 | `area_value: Mapped[float]` / `area_unit: Mapped[AreaUnit]` / `area_sqft: Mapped[float]` | Stores both the seller's original input (`area_value`, `area_unit`) and the pre-computed `area_sqft` so range queries and sorting run fast in SQLite. |
| 123–126 | `price_inr: Mapped[int] = mapped_column(Integer, nullable=False)` | Stores price in whole rupees as `Integer` instead of `Float` to avoid binary floating-point rounding bugs with money. |
| 129–137 | `owner_name: Mapped[str]` / `owner_phone: Mapped[str]` | Stores owner name and normalized 10-digit phone in the database (never exposed directly in public responses). |
| 140–148 | `status: Mapped[ListingStatus] = mapped_column(..., default=ListingStatus.DRAFT)` | Stores workflow status, defaulting every newly created listing to `draft`. |
| 150–154 | `is_deleted: Mapped[bool] = mapped_column(Boolean, default=False)` | Soft-delete flag so deleted rows remain preserved in SQLite while acting deleted to public callers. |
| 157–168 | `created_at` / `updated_at` (`DateTime(timezone=True)`) | Automatically records UTC creation time and refreshes `updated_at` via `onupdate=utc_now`. |

---

## `app/data/states.py`

This file holds the official list of all 28 Indian states and 8 union territories plus a lowercase lookup dictionary. `app/schemas.py` imports `STATE_LOOKUP` to validate and normalize the `state` field.

| LINE | CODE | WHAT IT DOES, AND WHY |
| :--- | :--- | :--- |
| 1–40 | `VALID_STATES = (...)` | Stores the 36 official Indian state and UT names in an immutable `tuple` so the list cannot be modified accidentally at runtime. |
| 41 | `STATE_LOOKUP = {}` | Creates an empty dictionary for fast case-insensitive state lookup. |
| 42–43 | `for state in VALID_STATES: STATE_LOOKUP[state.lower()] = state` | Maps lowercase names (like `"karnataka"`) to canonical official casing (`"Karnataka"`), so user input is normalized cleanly. |

---

## `app/schemas.py`

This file defines Pydantic v2 schemas for validating incoming requests and formatting public responses without leaking private data. `app/routers/listings.py`, `scripts/import_csv.py`, and `tests/` use these schemas.

| LINE | CODE | WHAT IT DOES, AND WHY |
| :--- | :--- | :--- |
| 1–4 | Imports (`datetime`, `pydantic`, `app.models`, `STATE_LOOKUP`) | Imports Pydantic v2 validation tools, enums/model types, and state lookup data. |
| 9–13 | `def normalize_state(value: str) -> str:` | Looks up `value.lower()` in `STATE_LOOKUP` and raises `ValueError` if missing. Extracted into a helper so `ListingCreate` and `ListingUpdate` share the same rule without duplication. |
| 17–25 | `def normalize_phone(value: str) -> str:` | Strips spaces and an optional `+91` prefix (`cleaned[3:]`), then checks for 10 digits starting with `6`, `7`, `8`, or `9`. Shared by both create and update schemas. |
| 27–28 | `def mask_phone(phone: str) -> str: return "******" + phone[-4:]` | Keeps only the last 4 digits (`phone[-4:]`) and masks the first 6 digits with stars so the full number is hidden. |
| 30–31 | `class ListingCreate(BaseModel):` / `model_config = ConfigDict(str_strip_whitespace=True)` | Input schema for creating listings; `str_strip_whitespace=True` trims accidental leading/trailing spaces before length checks run. |
| 33–43 | Field definitions (`title`, `property_type`, `state`, ..., `owner_phone`) | Enforces field types, string lengths (`min_length`, `max_length`), and strictly positive numbers (`gt=0`). |
| 44–50 | `@field_validator("state")` & `@field_validator("owner_phone")` | Calls `normalize_state` and `normalize_phone` during validation (`@classmethod` is required by Pydantic v2). |
| 52–65 | `class ListingUpdate(BaseModel):` with optional `\| None` fields | Partial update schema for `PATCH`: every field defaults to `None` while keeping the same length and `gt=0` rules when provided. |
| 66–78 | `validate_state` & `validate_phone` on `ListingUpdate` | Skips validation when a field is `None` (not sent in `PATCH`), otherwise runs the shared normalizer helpers. |
| 80–81 | `class ListingStatusUpdate(BaseModel): status: ListingStatus` | Validates the body of `POST /listings/{id}/status` against `ListingStatus`. |
| 83–100 | `class ListingPublic(BaseModel): ...` | Public response schema: includes `price_per_sqft` and `owner_phone_masked` while omitting `owner_phone` and `is_deleted` so private/internal fields can never leak. |
| 102–123 | `@classmethod def from_listing(cls, listing: Listing)` | Computes `price_per_sqft` (`round(price_inr / area_sqft, 2)`), masks `owner_phone`, and builds `ListingPublic` from a database row in one central place. |
| 125–129 | `class ListingListResponse(BaseModel):` (`total`, `limit`, `offset`, `items`) | Shapes the paginated search response returned by `GET /listings`. |

---

## `app/services/area.py`

This file converts any of the 6 supported area units into square feet using the project's exact conversion constants. `app/routers/listings.py`, `scripts/import_csv.py`, and `tests/test_listings.py` use `convert_to_sqft`.

| LINE | CODE | WHAT IT DOES, AND WHY |
| :--- | :--- | :--- |
| 1 | `from app.models import AreaUnit` | Imports the `AreaUnit` enum so keys match the database/schema unit choices. |
| 3–10 | `AREA_TO_SQFT: dict[AreaUnit, float] = {...}` | Stores all 6 exact square-feet multipliers in a single lookup dictionary instead of a long `if/elif` chain. |
| 13 | `def convert_to_sqft(area_value: float, area_unit: AreaUnit) -> float:` | Converts a positive area measurement into square feet. |
| 14–15 | `if area_value <= 0: raise ValueError(...)` | Guards against invalid zero or negative values even if called directly outside Pydantic. |
| 16–18 | `factor = AREA_TO_SQFT.get(area_unit)` / `if factor is None: raise ValueError(...)` | Safely fetches the unit multiplier and raises a clear error if an unsupported unit is passed. |
| 19 | `return round(area_value * factor, 4)` | Multiplies by the factor and rounds to 4 decimals (preserving `10.7639` for `sq_m` while removing binary float artifacts). |

---

## `app/services/status.py`

This file keeps all listing status workflow rules in one dictionary and validates status transitions. `app/routers/listings.py` calls `validate_status_transition` and catches `InvalidStatusTransitionError`.

| LINE | CODE | WHAT IT DOES, AND WHY |
| :--- | :--- | :--- |
| 1 | `from app.models import ListingStatus` | Imports `ListingStatus` so transition keys and values stay strongly typed. |
| 3–8 | `ALLOWED_TRANSITIONS: dict[ListingStatus, set[ListingStatus]] = {...}` | Central transition map (`draft -> submitted`, `submitted -> verified/rejected`, `rejected -> draft`, `verified -> set()`). Using `set()` (not `{}`) creates an empty set because `{}` creates a dict. |
| 11–12 | `class InvalidStatusTransitionError(Exception): pass` | Custom exception separating business-rule validation from HTTP status codes inside `services/`. |
| 15–18 | `def validate_status_transition(current_status, new_status) -> None:` | Checks whether moving from `current_status` to `new_status` is permitted. |
| 19–23 | `allowed_next = ALLOWED_TRANSITIONS.get(...)` / `raise InvalidStatusTransitionError(...)` | Rejects any unlisted transition with a descriptive message like `"Cannot change status from verified to draft"`. |

---

## `app/routers/listings.py`

This file implements all `/listings` API endpoints (create, search/filter/sort/paginate, get one, partial update, soft delete, and status change). `app/main.py` mounts this router onto the FastAPI application.

| LINE | CODE | WHAT IT DOES, AND WHY |
| :--- | :--- | :--- |
| 2–20 | Imports (`Literal`, `FastAPI`, `SQLAlchemy`, `app.*`) | Imports FastAPI routing/query tools, SQLAlchemy query functions (`select`, `func`, `or_`), models, schemas, and services. |
| 23 | `router = APIRouter(prefix="/listings", tags=["Listings"])` | Groups all listing routes under the `/listings` prefix and labels them `"Listings"` in Swagger UI (`/docs`). |
| 27–32 | `SORT_OPTIONS = {...}` | Maps the 4 allowed `sort` names to SQLAlchemy `.asc()` / `.desc()` expressions in one dictionary rather than `if/elif` branches. |
| 36–74 | `@router.post("", response_model=ListingPublic, status_code=status.HTTP_201_CREATED)` `def create_listing(...)` | Validates input with `ListingCreate`, computes `area_sqft`, creates a `Listing` starting in `draft`, commits and refreshes (`db.refresh` loads `id` and timestamps), and returns `ListingPublic` (`201 Created`). |
| 78–178 | `@router.get("", response_model=ListingListResponse)` `def list_listings(...)` | Builds a `filters` list starting with `is_deleted.is_(False)`, adds any active filters (`state`, `district`, `property_type`, `status_filter` aliased to `"status"` so it doesn't shadow `fastapi.status`, price/area ranges, and case-insensitive `ilike` search `q` across `title` and `locality`), computes total count separately, sorts, paginates with `limit` (`<= 50`) and `offset`, and returns `ListingListResponse`. |
| 182–189 | `@router.get("/{listing_id}", response_model=ListingPublic)` `def get_listing(...)` | Fetches one active listing using `get_active_listing_or_404` and returns its public view. |
| 193–206 | `def get_active_listing_or_404(db, listing_id) -> Listing:` | Looks up a listing by primary key (`db.get`) and raises `404` if missing or soft-deleted. Shared by 4 endpoints to avoid duplicate `404` checks. |
| 210–247 | `@router.patch("/{listing_id}", response_model=ListingPublic)` `def update_listing(...)` | Rejects edits with `409` unless status is `draft` or `rejected`; applies only sent fields via `model_dump(exclude_unset=True)` + `setattr`; recalculates `area_sqft` if `area_value` or `area_unit` changed. |
| 251–266 | `@router.delete("/{listing_id}", status_code=status.HTTP_204_NO_CONTENT)` `def delete_listing(...)` | Marks `listing.is_deleted = True` (soft delete) and commits, returning `204 No Content`. |
| 270–298 | `@router.post("/{listing_id}/status", response_model=ListingPublic)` `def change_listing_status(...)` | Calls `validate_status_transition`, converts `InvalidStatusTransitionError` to `409 Conflict`, updates `status`, and commits. |

---

## `app/main.py`

This file is the application entry point that configures logging, creates SQLite tables, attaches the listings router, handles errors in a consistent JSON format, and exposes `GET /health`. Uvicorn runs `app.main:app`, and `tests/conftest.py` imports `app`.

| LINE | CODE | WHAT IT DOES, AND WHY |
| :--- | :--- | :--- |
| 1–9 | Imports (`logging`, `FastAPI`, `HTTPException`, `Request`, `RequestValidationError`, `JSONResponse`, `app.*`) | Imports FastAPI exception types, logging, config, database setup, and the listings router. |
| 11–15 | `logging.basicConfig(...)` / `logger = logging.getLogger(__name__)` | Configures standard Python `logging` (with timestamps and severity level from `LOG_LEVEL`) instead of `print()`. |
| 17 | `Base.metadata.create_all(bind=engine)` | Automatically creates database tables if they do not exist yet on startup. |
| 19–20 | `app = FastAPI(...)` / `app.include_router(listing_router)` | Creates the FastAPI app and registers all routes from `app/routers/listings.py`. |
| 23–33 | `def error_response(code, message, details=None) -> JSONResponse:` | Shared helper returning the uniform `{"error": {"code", "message", "details"}}` JSON payload for all error handlers. |
| 36–45 | `@app.exception_handler(HTTPException)` `def http_exception_handler(...)` | Logs HTTP errors (`404`, `409`) as warnings and returns the consistent JSON error format. |
| 48–62 | `@app.exception_handler(RequestValidationError)` `def validation_exception_handler(...)` | Formats Pydantic `422` errors into clean `{"field", "reason"}` details inside the standard JSON error structure. |
| 65–68 | `@app.exception_handler(Exception)` `def unhandled_exception_handler(...)` | Logs full tracebacks for unexpected crashes privately while returning a safe `500` JSON message to clients. |
| 71–73 | `@app.get("/health")` `def health(): return {"status": "ok"}` | Simple synchronous health check endpoint returning HTTP `200`. |

---

## `scripts/import_csv.py`

This standalone script imports bulk property listings from `sample_listings.csv`, validates each row with `ListingCreate`, continues past bad rows, writes `import_errors.csv`, and logs the summary. Developers run it from the CLI, and `tests/test_listings.py` tests `import_listings_from_csv`.

| LINE | CODE | WHAT IT DOES, AND WHY |
| :--- | :--- | :--- |
| 2–8 | Imports (`csv`, `logging`, `sys`, `Path`, `ValidationError`, `Session`) | Imports standard CSV/file/logging modules and Pydantic/SQLAlchemy types. |
| 10–13 | `PROJECT_ROOT = ...` / `sys.path.insert(0, str(PROJECT_ROOT))` | Adds the repository root to `sys.path` before importing `app.*` so running `python scripts/import_csv.py` finds `app` cleanly. |
| 15–18 | `from app.database import ...` / `from app.models import ...` / `ListingCreate` / `convert_to_sqft` | Reuses the exact same model, Pydantic schema, and area conversion logic as the API so validation rules stay consistent. |
| 21–26 | `logging.basicConfig(...)` / `logger = logging.getLogger(__name__)` | Uses Python's `logging` module (not `print()`) for warnings and import summaries. |
| 29–36 | `def import_listings_from_csv(csv_path, error_path, db) -> tuple[int, int]:` | Accepts paths and a `Session` as parameters so both CLI execution and `pytest` can call it cleanly on separate databases. |
| 38–46 | `with csv_path.open(...)` / `csv.DictReader` / `cleaned_row` | Reads rows starting at line 2 (skipping header) and converts empty CSV strings `""` into `None` for optional fields. |
| 48–66 | `try: payload = ListingCreate(**cleaned_row)` / `except ValidationError ... continue` | Validates each row; on failure, logs and records `[row_number, column, reason]` and `continue`s to the next row instead of crashing the import. |
| 68–95 | `convert_to_sqft` / `Listing(...)` / `db.add(listing)` / `db.commit()` | Converts area to square feet, stages each valid `Listing` as `draft`, and commits all valid rows together. |
| 97–101 | `with error_path.open("w", ...)` / `csv.writer` | Writes `import_errors.csv` with header `row_number,column,reason` and all collected error rows. |
| 103–105 | `logger.info("%d imported, %d failed", imported_count, len(errors))` | Logs the final import summary and returns the counts. |
| 108–124 | `def main(): ...` / `if __name__ == "__main__": main()` | Creates tables if needed, opens/closes `SessionLocal()`, and runs only when executed directly as a script. |

---

## `tests/conftest.py`

This pytest configuration file provides an isolated `client` fixture backed by a fresh temporary SQLite database for every test. `pytest` automatically discovers it and injects `client` into tests in `tests/test_listings.py`.

| LINE | CODE | WHAT IT DOES, AND WHY |
| :--- | :--- | :--- |
| 2–8 | Imports (`sys`, `Path`, `pytest`, `TestClient`, `create_engine`, `sessionmaker`) | Imports path helpers, pytest, FastAPI's `TestClient`, and SQLAlchemy tools. |
| 10–12 | `PROJECT_ROOT = ...` / `sys.path.insert(0, str(PROJECT_ROOT))` | Ensures `app` can be imported when running `pytest` directly from the CLI. |
| 14–15 | `from app.database import Base, get_db` / `from app.main import app` | Imports the FastAPI `app`, `Base` metadata, and `get_db` dependency to override during tests. |
| 16–27 | `@pytest.fixture()` `def client(tmp_path):` / `create_engine` / `Base.metadata.create_all` | Builds a brand-new empty `test.db` inside pytest's temporary `tmp_path` folder so tests never touch `zameen.db`. |
| 29–34 | `def override_get_db(): ...` | Replacement dependency yielding sessions connected to `test.db` and closing them cleanly afterward. |
| 36–41 | `app.dependency_overrides[get_db] = override_get_db` / `yield test_client` / `clear()` / `dispose()` | Swaps `get_db` for `override_get_db`, yields `TestClient(app)` to the test, then clears overrides and disposes the engine on teardown. |

---

## `tests/test_listings.py`

This file contains 22 automated pytest tests verifying every requirement (F1–F9) without touching the real database. `pytest` executes every `test_*` function here using the `client` fixture from `tests/conftest.py`.

| LINE | CODE | WHAT IT DOES, AND WHY |
| :--- | :--- | :--- |
| 1–8 | Imports (`pytest`, `create_engine`, `sessionmaker`, `Base`, `AreaUnit`, `convert_to_sqft`, `import_listings_from_csv`) | Imports testing helpers and application functions tested directly. |
| 11–26 | `def make_payload(**overrides):` | Reusable helper returning a valid listing payload with `**overrides` so tests don't duplicate an 11-field dictionary. |
| 29–32 | `def test_health_check(client):` | Verifies `GET /health` returns HTTP `200` and `{"status": "ok"}`. |
| 35–43 | `def test_create_listing_and_phone_masking(client):` | Checks `POST /listings` returns `201`, `draft` status, `area_sqft`, `price_per_sqft`, `owner_phone_masked`, and never exposes `owner_phone`. |
| 46–54 | `def test_create_normalizes_state_and_plus91_phone(client):` | Verifies lowercase state names normalize to official casing and `+91` phones mask cleanly. |
| 57–70 | `test_validation_error_*` (3 tests) | Verifies invalid state, invalid mobile prefix, negative price, and short title all return `422`. |
| 73–85 | `@pytest.mark.parametrize(...)` `def test_area_conversion_all_units(...)` | Tests all 6 units (`sq_ft`, `sq_m`, `acre`, `hectare`, `guntha`, `cent`) in one parameterized test without repetition. |
| 88–103 | `test_patch_recalculates_area_sqft` / `test_patch_submitted_listing_returns_409` | Checks `PATCH` recalculates `area_sqft` on unit/value updates and blocks edits with `409` once `submitted`. |
| 106–118 | `test_soft_delete_hides_listing_and_returns_404` / `test_missing_listing_returns_404` | Checks soft delete returns `204`, hides the listing from search/`GET`, and verifies `404` across missing IDs. |
| 121–141 | `test_status_workflow_all_allowed_transitions` / `test_status_workflow_disallowed_transition_returns_409` | Tests all 4 valid transitions (`draft→submitted→rejected→draft→submitted→verified`) and verifies invalid jumps return `409`. |
| 144–166 | `def test_filters_and_sorting(client):` | Verifies `state`, `max_price`, and `q` search filters work properly. |
| 169–180 | `def test_pagination_limit_and_offset(client):` | Verifies `sort=price_asc`, `limit`, `offset`, `total`, and `422` when `limit=51` (> 50). |
| 183–198 | `def test_csv_import_on_separate_db(tmp_path):` | Runs `import_listings_from_csv` on a temporary DB and asserts `24 imported, 6 failed` and `import_errors.csv` creation. |
| 201–215 | `def test_consistent_json_error_format(client):` | Verifies both `404` and `422` errors return the standard `{"error": {"code", "message", "details"}}` structure. |
