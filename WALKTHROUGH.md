# Zameen IQ Listings Service: Code Walkthrough

A guided tour of every file I wrote for the **Zameen IQ Listings Service**: what each file does, who uses it, and why each line is written the way it is.

## Contents

1. [Overview](#1-overview)
2. [How the pieces fit together](#2-how-the-pieces-fit-together)
3. [API at a glance](#3-api-at-a-glance)
4. [Key design decisions](#4-key-design-decisions)
5. [Starter and configuration files](#5-starter-and-configuration-files)
6. [File-by-file walkthrough](#6-file-by-file-walkthrough)
7. [Running, importing and testing](#7-running-importing-and-testing)

---

## 1. Overview

The service is a **FastAPI + SQLAlchemy 2 + SQLite** backend for property listings in India. It lets sellers create listings, moves them through a review workflow, and lets buyers search them without ever seeing private data.

| Capability | Where it lives |
| :--- | :--- |
| Configuration via environment variables | `app/config.py` |
| Database engine, session, per-request dependency | `app/database.py` |
| Table definition and enums | `app/models.py` |
| Validation, normalization, public response shapes | `app/schemas.py`, `app/data/states.py` |
| Area unit conversion | `app/services/area.py` |
| Status workflow rules | `app/services/status.py` |
| HTTP endpoints | `app/routers/listings.py` |
| App wiring, error format, health check | `app/main.py` |
| Bulk CSV import | `scripts/import_csv.py` |
| Automated tests | `tests/conftest.py`, `tests/test_listings.py` |

---

## 2. How the pieces fit together

### Dependency map

```mermaid
flowchart TD
    config["app/config.py"] --> database["app/database.py"]
    database --> models["app/models.py"]
    models --> schemas["app/schemas.py"]
    states["app/data/states.py"] --> schemas
    models --> area["services/area.py"]
    models --> status["services/status.py"]
    schemas --> router["routers/listings.py"]
    area --> router
    status --> router
    database --> router
    router --> main["app/main.py"]
    config --> main
    database --> main
    schemas --> csv["scripts/import_csv.py"]
    area --> csv
    database --> csv
    main --> conftest["tests/conftest.py"]
    conftest --> tests["tests/test_listings.py"]
    csv --> tests
```

### Request lifecycle: `POST /listings`

1. The request hits a route in `app/routers/listings.py` (mounted by `app/main.py`).
2. FastAPI validates the body with `ListingCreate`. This trims whitespace, normalizes `state`, and normalizes `owner_phone`. Failures become a `422`.
3. `get_db` supplies a fresh session for this request.
4. `convert_to_sqft` computes `area_sqft` from `area_value` and `area_unit`.
5. A `Listing` row is created with status `draft`, then committed and refreshed.
6. The row is converted by `ListingPublic.from_listing`, which adds `price_per_sqft`, masks the phone, and drops private fields. The client gets a `201`.
7. If anything raises, the handlers in `app/main.py` return the uniform JSON error shape.

### Listing status workflow

```mermaid
stateDiagram-v2
    [*] --> draft
    draft --> submitted
    submitted --> verified
    submitted --> rejected
    rejected --> draft
    verified --> [*]
```

`verified` is terminal. `PATCH` edits are allowed only in `draft` or `rejected`.

---

## 3. API at a glance

| Method | Path | Purpose | Success |
| :--- | :--- | :--- | :--- |
| `GET` | `/health` | Liveness check | `200` |
| `POST` | `/listings` | Create a listing (starts as `draft`) | `201` |
| `GET` | `/listings` | Search, filter, sort, paginate (`limit` ≤ 50) | `200` |
| `GET` | `/listings/{id}` | Fetch one active listing | `200` |
| `PATCH` | `/listings/{id}` | Partial update (only `draft` or `rejected`) | `200` |
| `DELETE` | `/listings/{id}` | Soft delete | `204` |
| `POST` | `/listings/{id}/status` | Change status via the workflow | `200` |

**Error format (all errors):**

```json
{ "error": { "code": "...", "message": "...", "details": null } }
```

| Status | Meaning |
| :--- | :--- |
| `404` | Listing missing or soft-deleted |
| `409` | Edit blocked by status, or invalid status transition |
| `422` | Validation failure; `details` is a list of `{field, reason}` |
| `500` | Unexpected error; safe message only, traceback logged privately |

---

## 4. Key design decisions

- **Price stored as `Integer` rupees.** Floats introduce binary rounding bugs with money.
- **`area_sqft` is pre-computed and stored.** The seller's original `area_value` and `area_unit` are kept too, so range filters and sorting stay fast in SQLite.
- **Soft delete (`is_deleted`).** Rows are preserved but behave as deleted for every public caller.
- **Private data never leaves the API.** `ListingPublic` omits `owner_phone` and `is_deleted`, and exposes only `owner_phone_masked` (`******` plus the last 4 digits).
- **One source of truth for rules.** State and phone normalizers are shared between create and update schemas, the CSV importer reuses `ListingCreate` and `convert_to_sqft`, and transition rules live in one dictionary.
- **Business rules stay out of HTTP.** `services/` raises plain exceptions such as `InvalidStatusTransitionError`, and the router translates them into status codes.
- **Config via environment.** `DATABASE_URL` and `LOG_LEVEL` can change without touching code, which is how tests swap databases.
- **Tests are isolated.** Every test gets a fresh temporary SQLite database and never touches `zameen.db`.

---

## 5. Starter and configuration files

| File | Purpose |
| :--- | :--- |
| `app/__init__.py` | Marks `app/` as a package so `app.models`, `app.schemas`, etc. import cleanly. |
| `requirements.txt` | Pinned versions of `fastapi`, `uvicorn`, `sqlalchemy`, `python-dotenv`, `pytest`, `httpx`. Recreate the environment with `pip install -r requirements.txt`. |
| `.env.example` | Template of supported variables (`DATABASE_URL`, `LOG_LEVEL`) with no secrets committed. |
| `.gitignore` | Excludes `.venv/`, `__pycache__/`, `*.pyc`, `.env`, `*.db`, `.DS_Store`, `import_errors.csv`, `.pytest_cache/`. |
| `sample_listings.csv` | 30 made-up rows: 24 valid (covering all property types and area units) and 6 deliberately invalid, for testing the importer. |

---

## 6. File-by-file walkthrough

### `app/config.py`

Loads settings from environment variables or a `.env` file, with safe local defaults.
**Used by:** `app/database.py` (`DATABASE_URL`), `app/main.py` (`LOG_LEVEL`).

| Line | Code | What it does, and why |
| :--- | :--- | :--- |
| 2 | `import os` | Reads environment variables with the standard library, so no extra dependency. |
| 4 | `from dotenv import load_dotenv` | Lets settings in a local `.env` load automatically. |
| 6 | `load_dotenv()` | Reads `.env` if present and does nothing if missing, so the app still runs on defaults. |
| 8–11 | `DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./zameen.db")` | Connection string, defaulting to local SQLite. Keeping it in config lets tests or servers swap databases without code changes. |
| 12 | `LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")` | Logging verbosity, adjustable via the environment. |

---

### `app/database.py`

Configures the SQLAlchemy 2 engine, session factory, declarative `Base`, and the `get_db` dependency.
**Used by:** `app/models.py` (inherits `Base`), `app/main.py` (`Base`, `engine`), `app/routers/listings.py` (`get_db`), `scripts/import_csv.py` (`SessionLocal`).

| Line | Code | What it does, and why |
| :--- | :--- | :--- |
| 1 | `from sqlalchemy import create_engine` | Opens the connection bridge to SQLite. |
| 3 | `from sqlalchemy.orm import sessionmaker, DeclarativeBase` | SQLAlchemy 2's base class for models and the session factory. |
| 4 | `from app.config import DATABASE_URL` | Reads the URL from config instead of hardcoding it. |
| 7–11 | `engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})` | Creates the engine. `check_same_thread=False` is needed for SQLite because FastAPI runs regular `def` endpoints in worker threads. |
| 13–15 | `SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)` | Session factory. `autocommit=False` prevents partial changes from saving before `db.commit()`. |
| 17 | `class Base(DeclarativeBase):` | Parent of all models so SQLAlchemy tracks table schemas. |
| 18 | `pass` | Placeholder, since `Base` needs no extra fields yet. |
| 20 | `def get_db():` | FastAPI dependency supplying one fresh session per request. |
| 21 | `db = SessionLocal()` | Opens a session for the incoming request. |
| 22 | `try:` | Guarantees the `finally:` cleanup runs even if the endpoint raises. |
| 23 | `yield db` | Hands `db` to the endpoint, then resumes after the response is sent (unlike `return`). |
| 24–25 | `finally: db.close()` | Closes the session so connections never leak. |

---

### `app/models.py`

Defines the choice enums (`PropertyType`, `AreaUnit`, `ListingStatus`) and the 17-column `Listing` table.
**Used by:** `app/schemas.py`, `app/services/area.py`, `app/services/status.py`, `app/routers/listings.py`, `scripts/import_csv.py`, `tests/`.

| Line | Code | What it does, and why |
| :--- | :--- | :--- |
| 2–3 | `from datetime import datetime, timezone` / `from enum import StrEnum` | UTC timestamp helpers, plus `StrEnum` so members behave like plain strings. |
| 5–13 | `from sqlalchemy import (...)` / `from sqlalchemy.orm import Mapped, mapped_column` | Column types and SQLAlchemy 2 typed mapping helpers (`SAEnum` alias avoids clashing with Python's `Enum`). |
| 15 | `from app.database import Base` | Lets `Listing` register as a table. |
| 19–24 | `class PropertyType(StrEnum): ...` | Restricts `property_type` to the 5 allowed categories. |
| 28–34 | `class AreaUnit(StrEnum): ...` | Restricts `area_unit` to 6 units: `sq_ft`, `sq_m`, `acre`, `hectare`, `guntha`, `cent`. |
| 38–42 | `class ListingStatus(StrEnum): ...` | Restricts `status` to `draft`, `submitted`, `verified`, `rejected`. |
| 46–47 | `def enum_values(enum_class): return [item.value for item in enum_class]` | Returns lowercase `.value` strings so SQLAlchemy stores `"draft"`, not `"DRAFT"`. |
| 51–52 | `def utc_now(): return datetime.now(timezone.utc)` | Returns the current UTC time for created/updated stamps. |
| 56–58 | `class Listing(Base):` / `__tablename__ = "listings"` | Defines the `listings` table. |
| 61–65 | `id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)` | Auto-incrementing primary key. |
| 68–71 | `title: Mapped[str] = mapped_column(String(120), nullable=False)` | Required title, up to 120 characters. |
| 72–79 | `property_type: Mapped[PropertyType] = mapped_column(SAEnum(...), nullable=False)` | Required enum column storing the lowercase string (`native_enum=False` keeps SQLite portable). |
| 81–89 | `state: Mapped[str]` / `district: Mapped[str]` | Required location text (`String(80)` and `String(60)`). |
| 91–100 | `locality: Mapped[str \| None]` / `survey_number: Mapped[str \| None]` | Optional village/area and land-record reference (`nullable=True`). |
| 103–120 | `area_value: Mapped[float]` / `area_unit: Mapped[AreaUnit]` / `area_sqft: Mapped[float]` | Stores the seller's original input plus the pre-computed `area_sqft`, so range queries and sorting are fast. |
| 123–126 | `price_inr: Mapped[int] = mapped_column(Integer, nullable=False)` | Whole rupees as `Integer`, avoiding float rounding bugs with money. |
| 129–137 | `owner_name: Mapped[str]` / `owner_phone: Mapped[str]` | Owner name and normalized 10-digit phone. Never exposed directly in public responses. |
| 140–148 | `status: Mapped[ListingStatus] = mapped_column(..., default=ListingStatus.DRAFT)` | Workflow status; every new listing starts as `draft`. |
| 150–154 | `is_deleted: Mapped[bool] = mapped_column(Boolean, default=False)` | Soft-delete flag: rows stay in SQLite but act deleted to public callers. |
| 157–168 | `created_at` / `updated_at` (`DateTime(timezone=True)`) | Records UTC creation time and refreshes `updated_at` via `onupdate=utc_now`. |

---

### `app/data/states.py`

The official list of 28 states and 8 union territories, plus a lowercase lookup dictionary.
**Used by:** `app/schemas.py` (`STATE_LOOKUP`).

| Line | Code | What it does, and why |
| :--- | :--- | :--- |
| 1–40 | `VALID_STATES = (...)` | 36 official names in an immutable `tuple`, so it can't be modified at runtime. |
| 41 | `STATE_LOOKUP = {}` | Empty dict for fast case-insensitive lookup. |
| 42–43 | `for state in VALID_STATES: STATE_LOOKUP[state.lower()] = state` | Maps `"karnataka"` to the canonical `"Karnataka"`, so user input is normalized. |

---

### `app/schemas.py`

Pydantic v2 schemas that validate incoming requests and shape public responses without leaking private data.
**Used by:** `app/routers/listings.py`, `scripts/import_csv.py`, `tests/`.

| Line | Code | What it does, and why |
| :--- | :--- | :--- |
| 1–4 | Imports (`datetime`, `pydantic`, `app.models`, `STATE_LOOKUP`) | Validation tools, enums and model types, and state data. |
| 9–13 | `def normalize_state(value: str) -> str:` | Looks up `value.lower()` in `STATE_LOOKUP`, raising `ValueError` if missing. A shared helper so create and update use one rule. |
| 17–25 | `def normalize_phone(value: str) -> str:` | Strips spaces and an optional `+91` prefix (`cleaned[3:]`), then checks for 10 digits starting with `6`, `7`, `8` or `9`. |
| 27–28 | `def mask_phone(phone: str) -> str: return "******" + phone[-4:]` | Keeps the last 4 digits and masks the first 6. |
| 30–31 | `class ListingCreate(BaseModel):` / `model_config = ConfigDict(str_strip_whitespace=True)` | Input schema for creation. Whitespace is trimmed before length checks run. |
| 33–43 | Field definitions (`title`, `property_type`, `state`, ..., `owner_phone`) | Enforces types, lengths (`min_length`, `max_length`), and strictly positive numbers (`gt=0`). |
| 44–50 | `@field_validator("state")` and `@field_validator("owner_phone")` | Call the normalizers during validation (`@classmethod` is required in Pydantic v2). |
| 52–65 | `class ListingUpdate(BaseModel):` with optional `\| None` fields | Partial-update schema for `PATCH`: every field defaults to `None`, with the same length and `gt=0` rules when provided. |
| 66–78 | `validate_state` and `validate_phone` on `ListingUpdate` | Skip validation when a field is `None` (not sent), otherwise run the shared normalizers. |
| 80–81 | `class ListingStatusUpdate(BaseModel): status: ListingStatus` | Validates the body of `POST /listings/{id}/status`. |
| 83–100 | `class ListingPublic(BaseModel): ...` | Public response: includes `price_per_sqft` and `owner_phone_masked`, omits `owner_phone` and `is_deleted`, so private fields can't leak. |
| 102–123 | `@classmethod def from_listing(cls, listing: Listing)` | Computes `price_per_sqft` (`round(price_inr / area_sqft, 2)`), masks the phone, and builds `ListingPublic` from a row in one central place. |
| 125–129 | `class ListingListResponse(BaseModel):` (`total`, `limit`, `offset`, `items`) | Shapes the paginated response of `GET /listings`. |

---

### `app/services/area.py`

Converts any of the 6 area units to square feet using the project's exact constants.
**Used by:** `app/routers/listings.py`, `scripts/import_csv.py`, `tests/test_listings.py`.

| Line | Code | What it does, and why |
| :--- | :--- | :--- |
| 1 | `from app.models import AreaUnit` | Keys match the database and schema unit choices. |
| 3–10 | `AREA_TO_SQFT: dict[AreaUnit, float] = {...}` | All 6 multipliers in one lookup dict instead of a long `if/elif` chain. |
| 13 | `def convert_to_sqft(area_value: float, area_unit: AreaUnit) -> float:` | Converts a positive measurement into square feet. |
| 14–15 | `if area_value <= 0: raise ValueError(...)` | Guards against zero or negative values even when called outside Pydantic. |
| 16–18 | `factor = AREA_TO_SQFT.get(area_unit)` / `if factor is None: raise ValueError(...)` | Safe lookup with a clear error for unsupported units. |
| 19 | `return round(area_value * factor, 4)` | Rounds to 4 decimals, preserving `10.7639` for `sq_m` while removing float artifacts. |

---

### `app/services/status.py`

Keeps all workflow rules in one dictionary and validates transitions.
**Used by:** `app/routers/listings.py` (`validate_status_transition`, `InvalidStatusTransitionError`).

| Line | Code | What it does, and why |
| :--- | :--- | :--- |
| 1 | `from app.models import ListingStatus` | Keeps transition keys and values typed. |
| 3–8 | `ALLOWED_TRANSITIONS: dict[ListingStatus, set[ListingStatus]] = {...}` | The transition map: `draft → submitted`, `submitted → verified/rejected`, `rejected → draft`, `verified → set()`. `set()` is used because `{}` would create a dict. |
| 11–12 | `class InvalidStatusTransitionError(Exception): pass` | Separates business-rule failures from HTTP codes inside `services/`. |
| 15–18 | `def validate_status_transition(current_status, new_status) -> None:` | Checks whether the move is permitted. |
| 19–23 | `allowed_next = ALLOWED_TRANSITIONS.get(...)` / `raise InvalidStatusTransitionError(...)` | Rejects unlisted moves with a message like `"Cannot change status from verified to draft"`. |

---

### `app/routers/listings.py`

All `/listings` endpoints: create, search/filter/sort/paginate, get one, partial update, soft delete, status change.
**Used by:** `app/main.py` (mounts the router).

| Line | Code | What it does, and why |
| :--- | :--- | :--- |
| 2–20 | Imports (`Literal`, `FastAPI`, `SQLAlchemy`, `app.*`) | Routing and query tools, SQLAlchemy functions (`select`, `func`, `or_`), models, schemas, services. |
| 23 | `router = APIRouter(prefix="/listings", tags=["Listings"])` | Groups routes under `/listings` and labels them "Listings" in Swagger UI (`/docs`). |
| 27–32 | `SORT_OPTIONS = {...}` | Maps the 4 allowed `sort` names to `.asc()` / `.desc()` expressions instead of `if/elif` branches. |
| 36–74 | `@router.post("", ...)` `def create_listing(...)` | Validates with `ListingCreate`, computes `area_sqft`, creates a `draft` `Listing`, commits, refreshes (loads `id` and timestamps), and returns `ListingPublic` with `201`. |
| 78–178 | `@router.get("", response_model=ListingListResponse)` `def list_listings(...)` | Builds a `filters` list starting with `is_deleted.is_(False)`, then adds active filters: `state`, `district`, `property_type`, `status_filter` (aliased to `"status"` so it doesn't shadow `fastapi.status`), price and area ranges, and case-insensitive `ilike` search `q` across `title` and `locality`. Counts the total separately, sorts, paginates with `limit` (≤ 50) and `offset`. |
| 182–189 | `@router.get("/{listing_id}", ...)` `def get_listing(...)` | Fetches one active listing via `get_active_listing_or_404`. |
| 193–206 | `def get_active_listing_or_404(db, listing_id) -> Listing:` | `db.get` lookup that raises `404` if missing or soft-deleted. Shared by 4 endpoints. |
| 210–247 | `@router.patch("/{listing_id}", ...)` `def update_listing(...)` | Returns `409` unless status is `draft` or `rejected`. Applies only sent fields via `model_dump(exclude_unset=True)` plus `setattr`, and recalculates `area_sqft` if `area_value` or `area_unit` changed. |
| 251–266 | `@router.delete("/{listing_id}", status_code=204)` `def delete_listing(...)` | Sets `is_deleted = True` and commits (soft delete), returning `204`. |
| 270–298 | `@router.post("/{listing_id}/status", ...)` `def change_listing_status(...)` | Calls `validate_status_transition`, converts `InvalidStatusTransitionError` to `409`, updates `status`, commits. |

---

### `app/main.py`

The entry point. Configures logging, creates tables, attaches the router, formats errors consistently, and exposes `GET /health`.
**Used by:** Uvicorn (`app.main:app`) and `tests/conftest.py`.

| Line | Code | What it does, and why |
| :--- | :--- | :--- |
| 1–9 | Imports (`logging`, `FastAPI`, `HTTPException`, `Request`, `RequestValidationError`, `JSONResponse`, `app.*`) | Exception types, logging, config, database setup, and the router. |
| 11–15 | `logging.basicConfig(...)` / `logger = logging.getLogger(__name__)` | Standard logging with timestamps and the `LOG_LEVEL` severity, instead of `print()`. |
| 17 | `Base.metadata.create_all(bind=engine)` | Creates missing tables on startup. |
| 19–20 | `app = FastAPI(...)` / `app.include_router(listing_router)` | Creates the app and registers all listing routes. |
| 23–33 | `def error_response(code, message, details=None) -> JSONResponse:` | Shared helper producing the uniform `{"error": {"code", "message", "details"}}` payload. |
| 36–45 | `@app.exception_handler(HTTPException)` | Logs `404`/`409` as warnings and returns the consistent error format. |
| 48–62 | `@app.exception_handler(RequestValidationError)` | Turns Pydantic `422` errors into clean `{"field", "reason"}` details. |
| 65–68 | `@app.exception_handler(Exception)` | Logs full tracebacks privately and returns a safe `500` message to clients. |
| 71–73 | `@app.get("/health")` `def health(): return {"status": "ok"}` | Simple synchronous health check returning `200`. |

---

### `scripts/import_csv.py`

Bulk-imports listings from `sample_listings.csv`, validating each row with `ListingCreate`, skipping bad rows, writing `import_errors.csv`, and logging a summary.
**Used by:** developers via the CLI, and `tests/test_listings.py` (tests `import_listings_from_csv`).

| Line | Code | What it does, and why |
| :--- | :--- | :--- |
| 2–8 | Imports (`csv`, `logging`, `sys`, `Path`, `ValidationError`, `Session`) | CSV, file and logging modules plus Pydantic and SQLAlchemy types. |
| 10–13 | `PROJECT_ROOT = ...` / `sys.path.insert(0, str(PROJECT_ROOT))` | Adds the repo root to `sys.path` so `python scripts/import_csv.py` can find `app`. |
| 15–18 | `from app.database import ...` / `from app.models import ...` / `ListingCreate` / `convert_to_sqft` | Reuses the API's model, schema and area logic so rules stay consistent. |
| 21–26 | `logging.basicConfig(...)` / `logger = logging.getLogger(__name__)` | Logging for warnings and summaries, not `print()`. |
| 29–36 | `def import_listings_from_csv(csv_path, error_path, db) -> tuple[int, int]:` | Takes paths and a `Session` as parameters, so the CLI and `pytest` can each run it on separate databases. |
| 38–46 | `with csv_path.open(...)` / `csv.DictReader` / `cleaned_row` | Reads from line 2 (skipping the header) and converts empty strings `""` to `None` for optional fields. |
| 48–66 | `try: payload = ListingCreate(**cleaned_row)` / `except ValidationError ... continue` | Validates each row. On failure it records `[row_number, column, reason]` and moves on instead of crashing. |
| 68–95 | `convert_to_sqft` / `Listing(...)` / `db.add(listing)` / `db.commit()` | Converts area, stages each valid `Listing` as `draft`, and commits all valid rows together. |
| 97–101 | `with error_path.open("w", ...)` / `csv.writer` | Writes `import_errors.csv` with header `row_number,column,reason`. |
| 103–105 | `logger.info("%d imported, %d failed", imported_count, len(errors))` | Logs the summary and returns the counts. |
| 108–124 | `def main(): ...` / `if __name__ == "__main__": main()` | Creates tables if needed, opens and closes `SessionLocal()`, and runs only when executed directly. |

---

### `tests/conftest.py`

Provides an isolated `client` fixture backed by a fresh temporary SQLite database for every test.
**Used by:** `pytest` discovers it automatically and injects `client` into `tests/test_listings.py`.

| Line | Code | What it does, and why |
| :--- | :--- | :--- |
| 2–8 | Imports (`sys`, `Path`, `pytest`, `TestClient`, `create_engine`, `sessionmaker`) | Path helpers, pytest, FastAPI's `TestClient`, SQLAlchemy tools. |
| 10–12 | `PROJECT_ROOT = ...` / `sys.path.insert(0, str(PROJECT_ROOT))` | Makes `app` importable when running `pytest` from the CLI. |
| 14–15 | `from app.database import Base, get_db` / `from app.main import app` | Imports the app, metadata and the dependency to override. |
| 16–27 | `@pytest.fixture()` `def client(tmp_path):` / `create_engine` / `Base.metadata.create_all` | Builds a new empty `test.db` in pytest's `tmp_path`, so tests never touch `zameen.db`. |
| 29–34 | `def override_get_db(): ...` | Replacement dependency yielding sessions on `test.db`, closed cleanly afterward. |
| 36–41 | `app.dependency_overrides[get_db] = override_get_db` / `yield test_client` / `clear()` / `dispose()` | Swaps in the override, yields `TestClient(app)`, then clears overrides and disposes the engine on teardown. |

---

### `tests/test_listings.py`

22 automated tests covering every requirement (F1–F9) without touching the real database.

| Line | Test(s) | What it verifies |
| :--- | :--- | :--- |
| 1–8 | Imports (`pytest`, `create_engine`, `sessionmaker`, `Base`, `AreaUnit`, `convert_to_sqft`, `import_listings_from_csv`) | Testing helpers and the functions tested directly. |
| 11–26 | `make_payload(**overrides)` | Reusable valid payload with overrides, so tests don't repeat an 11-field dict. |
| 29–32 | `test_health_check` | `GET /health` returns `200` and `{"status": "ok"}`. |
| 35–43 | `test_create_listing_and_phone_masking` | `POST /listings` returns `201`, `draft`, `area_sqft`, `price_per_sqft`, `owner_phone_masked`, and never `owner_phone`. |
| 46–54 | `test_create_normalizes_state_and_plus91_phone` | Lowercase state names normalize, and `+91` phones mask cleanly. |
| 57–70 | `test_validation_error_*` (3 tests) | Invalid state, bad mobile prefix, negative price and short title all return `422`. |
| 73–85 | `test_area_conversion_all_units` (parametrized) | All 6 units convert correctly in one test. |
| 88–103 | `test_patch_recalculates_area_sqft` / `test_patch_submitted_listing_returns_409` | `PATCH` recalculates `area_sqft`, and edits are blocked with `409` once `submitted`. |
| 106–118 | `test_soft_delete_hides_listing_and_returns_404` / `test_missing_listing_returns_404` | Soft delete returns `204`, hides the listing from search and `GET`, and missing IDs return `404`. |
| 121–141 | `test_status_workflow_all_allowed_transitions` / `test_status_workflow_disallowed_transition_returns_409` | The full valid path (`draft→submitted→rejected→draft→submitted→verified`) works, and invalid jumps return `409`. |
| 144–166 | `test_filters_and_sorting` | `state`, `max_price` and `q` filters work. |
| 169–180 | `test_pagination_limit_and_offset` | `sort=price_asc`, `limit`, `offset`, `total`, and `422` when `limit=51`. |
| 183–198 | `test_csv_import_on_separate_db` | Runs the importer on a temporary DB, asserts `24 imported, 6 failed`, and checks `import_errors.csv` is created. |
| 201–215 | `test_consistent_json_error_format` | Both `404` and `422` return the standard `{"error": {"code", "message", "details"}}` shape. |

---

## 7. Running, importing and testing

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. (Optional) copy the env template and adjust values
cp .env.example .env

# 3. Start the API (Swagger UI at http://127.0.0.1:8000/docs)
uvicorn app.main:app --reload

# 4. Bulk-import the sample data
python scripts/import_csv.py

# 5. Run the test suite
pytest
```

After the import you should see a log line like `24 imported, 6 failed`, and any rejected rows will be listed in `import_errors.csv` as `row_number,column,reason`.