# Zameen IQ Listings Service

A backend REST API for land and property listings across India, built as part of the **Seaverse Python Developer Intern** project. It validates incoming property data, converts regional Indian land units to square feet, enforces a safe listing approval workflow, masks owner phone numbers in public responses, supports rich search/filtering/sorting/pagination, and provides a resilient bulk CSV importer.

---

## Tech Stack

- **Language:** Python 3.11+ (tested on Python 3.15.3)
- **Web Framework:** FastAPI (`0.168.1`) & Uvicorn (`0.57.0`)
- **Validation:** Pydantic v2
- **Database & ORM:** SQLite + SQLAlchemy 2 (`2.1.10`)
- **Configuration:** `python-dotenv` (`1.2.4`)
- **Testing:** `pytest` (`9.2.0`) & `httpx` (`0.29.0`)

---

## Implemented Features (F1–F9)

1. **Models, Schemas & Database (F1):** 17-column SQLAlchemy `Listing` model stored in SQLite, with separate Pydantic v2 schemas for create (`ListingCreate`), partial update (`ListingUpdate`), status change (`ListingStatusUpdate`), public output (`ListingPublic`), and paginated list (`ListingListResponse`).
2. **Strict Input Validation (F1):** Enforces title/district/owner lengths, positive `area_value` and `price_inr` (whole rupees as `int`), valid enums (`property_type`, `area_unit`, `status`), all 28 Indian states + 8 union territories (case-insensitive normalization), and 10-digit Indian mobile numbers starting with `6–9` (stripping spaces and optional `+91`).
3. **CRUD & Soft Delete (F2):** Full create, read, partial update (`PATCH`, restricted to `draft` or `rejected` listings), and soft delete (`DELETE` sets `is_deleted = True`, returning `404` on GET and hiding from search).
4. **Search, Filter, Sort & Pagination (F3):** `GET /listings` supports filtering by `state`, `district`, `property_type`, `status`, `min_price`, `max_price`, `min_area_sqft`, `max_area_sqft`, and keyword `q` (searching `title` and `locality`); sorting (`newest`, `price_asc`, `price_desc`, `area_desc`); and `limit` (default `20`, max `50`) + `offset` pagination with `total` count.
5. **Area Unit Conversion (F4):** `app/services/area.py` converts `sq_ft`, `sq_m` (`10.7639`), `acre` (`43560`), `hectare` (`107639.1`), `guntha` (`1089`), and `cent` (`435.6`) into `area_sqft`, and automatically recalculates on `PATCH` when `area_value` or `area_unit` changes.
6. **Status Workflow (F5):** Centralized transition rules in `app/services/status.py` allowing only `draft → submitted`, `submitted → verified`, `submitted → rejected`, and `rejected → draft`. Disallowed transitions return `409 Conflict`.
7. **Computed & Private Fields (F6):** Every public listing response computes `price_per_sqft` (rounded to 2 decimals) and masks `owner_phone` as `******XXXX` (`owner_phone_masked`). Full phone numbers are never returned.
8. **Bulk CSV Import (F7):** `scripts/import_csv.py` reads `sample_listings.csv` (30 made-up records including 6 invalid rows), imports valid rows, continues past errors, writes `import_errors.csv` (`row_number`, `column`, `reason`), and logs a summary (`24 imported, 6 failed`).
9. **Automated Testing (F8):** `tests/test_listings.py` contains 22 passing `pytest` tests using an isolated temporary SQLite test database via `tests/conftest.py`.
10. **Errors, Logging & Config (F9):** Consistent JSON error format (`{"error": {"code", "message", "details"}}`), Python `logging` module throughout the API and importer, and environment variable support via `.env.example`.

---

## Project Structure

```text
ZameenIQ/
├── app/
│   ├── main.py                # FastAPI app, table creation, logging, JSON error handlers
│   ├── config.py              # Environment configuration (DATABASE_URL, LOG_LEVEL)
│   ├── database.py            # SQLAlchemy engine, SessionLocal, Base, get_db dependency
│   ├── models.py              # Enums (PropertyType, AreaUnit, ListingStatus) & Listing table
│   ├── schemas.py             # Pydantic v2 input/output schemas, validation & phone masking
│   ├── data/
│   │   └── states.py          # Official 28 Indian states + 8 union territories & lookup dict
│   ├── services/
│   │   ├── area.py            # Area unit conversion to square feet
│   │   └── status.py          # Centralized status workflow rules
│   └── routers/
│       └── listings.py        # All /listings API endpoints
├── scripts/
│   └── import_csv.py          # Bulk CSV importer & error report generator
├── tests/
│   ├── conftest.py            # Isolated temporary SQLite test DB & TestClient fixture
│   └── test_listings.py       # 22 automated pytest tests
├── sample_listings.csv        # 30 made-up records (24 valid, 6 deliberately invalid)
├── requirements.txt           # Pinned Python dependencies
├── .env.example               # Example environment variables
├── README.md                  # Project documentation & usage guide
└── LEARNING_LOG.md            # Daily learning progress, debugging notes & AI disclosure
```

---

## Quick Setup (5 Commands)

```zsh
git clone https://github.com/shaikhrizwan988010-lang/seaverse-intern-python-mohammed_Rizwans.git
cd seaverse-intern-python-mohammed_Rizwans
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Optional environment configuration (defaults to `sqlite:///./zameen.db` and `LOG_LEVEL=INFO`):

```zsh
cp .env.example .env
```

Once the server is running:
- **Interactive Swagger UI:** `http://127.0.0.1:8000/docs`
- **Health Check:** `http://127.0.0.1:8000/health`

---

## Running Automated Tests

Tests use an isolated temporary SQLite database per test (`tmp_path`), so your local `zameen.db` is never modified:

```zsh
pytest -v
```

Expected result: **22 passed**.

---

## Running the Bulk CSV Importer

```zsh
python scripts/import_csv.py
```

This validates every row in `sample_listings.csv`, inserts the 24 valid rows into the configured SQLite database, writes the 6 invalid rows to `import_errors.csv`, and logs:

```text
24 imported, 6 failed
```

---

## API Endpoints Overview

| Method & Path | Purpose | Status Codes |
| :--- | :--- | :--- |
| `GET /health` | Health check (`{"status": "ok"}`) | `200` |
| `POST /listings` | Create a new listing (always starts as `draft`) | `201`, `422` |
| `GET /listings` | Search, filter, sort, and paginate active listings | `200`, `422` |
| `GET /listings/{listing_id}` | Get one active listing by ID | `200`, `404` |
| `PATCH /listings/{listing_id}` | Partial update (only allowed when `draft` or `rejected`) | `200`, `404`, `409`, `422` |
| `DELETE /listings/{listing_id}` | Soft delete (`is_deleted = true`) | `204`, `404` |
| `POST /listings/{listing_id}/status` | Transition status (`draft → submitted → verified/rejected`, `rejected → draft`) | `200`, `404`, `409`, `422` |

### Consistent Error Response Format

All HTTP errors (`404`, `409`), validation errors (`422`), and unexpected errors (`500`) return the same JSON structure:

```json
{
  "error": {
    "code": 409,
    "message": "Cannot change status from verified to draft",
    "details": []
  }
}
```

---

## Example API Requests

> **Note:** All names, phone numbers, and property records below are completely made-up test data.

### 1. Health Check
```zsh
curl http://127.0.0.1:8000/health
```

### 2. Create a Listing (`POST /listings`)
```zsh
curl -X POST http://127.0.0.1:8000/listings \
  -H "Content-Type: application/json" \
  -d '{
    "title": "2 acre farmland near Srirangapatna",
    "property_type": "agricultural_land",
    "state": "karnataka",
    "district": "Mandya",
    "locality": "Srirangapatna",
    "survey_number": "112/3A",
    "area_value": 2,
    "area_unit": "acre",
    "price_inr": 4500000,
    "owner_name": "Test Owner",
    "owner_phone": "+91 90000 00001"
  }'
```

### 3. Get One Listing (`GET /listings/1`)
```zsh
curl http://127.0.0.1:8000/listings/1
```

### 4. Search, Filter, Sort & Paginate (`GET /listings`)
```zsh
curl "http://127.0.0.1:8000/listings?state=Karnataka&min_price=1000000&max_price=10000000&q=Srirangapatna&sort=price_asc&limit=20&offset=0"
```

### 5. Update a Draft/Rejected Listing (`PATCH /listings/1`)
```zsh
curl -X PATCH http://127.0.0.1:8000/listings/1 \
  -H "Content-Type: application/json" \
  -d '{
    "area_value": 1,
    "area_unit": "hectare",
    "price_inr": 5200000
  }'
```

### 6. Change Status (`POST /listings/1/status`)
```zsh
curl -X POST http://127.0.0.1:8000/listings/1/status \
  -H "Content-Type: application/json" \
  -d '{"status": "submitted"}'
```

### 7. Soft Delete (`DELETE /listings/1`)
```zsh
curl -X DELETE http://127.0.0.1:8000/listings/1
```

---

## What Is Not Included (Optional Stretch Goals)

All required features (**F1–F9**) are implemented and verified. The optional bonus items from Section 3.4 of the project brief are not yet added:
- Database migrations with Alembic (tables are currently created via `Base.metadata.create_all`)
- Dockerfile
- GitHub Actions CI workflow (`ruff` + `pytest`)
- `GET /stats` endpoint
