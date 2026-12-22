#this code is taken from the chatGpt .i copy pasted the code .this is for testing the code.
#i undertamd the code 
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base
from app.models import AreaUnit
from app.services.area import convert_to_sqft
from scripts.import_csv import PROJECT_ROOT, import_listings_from_csv


def make_payload(**overrides):
    data = {
        "title": "2 acre farmland near Srirangapatna",
        "property_type": "agricultural_land",
        "state": "Karnataka",
        "district": "Mandya",
        "locality": "Srirangapatna",
        "survey_number": "112/3A",
        "area_value": 2,
        "area_unit": "acre",
        "price_inr": 4500000,
        "owner_name": "Test Owner",
        "owner_phone": "9000000001",
    }
    data.update(overrides)
    return data


def test_health_check(client):
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json() == {"status": "ok"}


def test_create_listing_and_phone_masking(client):
    res = client.post("/listings", json=make_payload())
    assert res.status_code == 201
    body = res.json()
    assert body["status"] == "draft"
    assert body["area_sqft"] == 87120.0
    assert body["price_per_sqft"] == 51.65
    assert body["owner_phone_masked"] == "******0001"
    assert "owner_phone" not in body


def test_create_normalizes_state_and_plus91_phone(client):
    res = client.post(
        "/listings",
        json=make_payload(state="tamil nadu", owner_phone="+91 90000 00002"),
    )
    assert res.status_code == 201
    body = res.json()
    assert body["state"] == "Tamil Nadu"
    assert body["owner_phone_masked"] == "******0002"


def test_validation_error_invalid_state(client):
    res = client.post("/listings", json=make_payload(state="Atlantis"))
    assert res.status_code == 422


def test_validation_error_invalid_phone(client):
    res = client.post("/listings", json=make_payload(owner_phone="5000000001"))
    assert res.status_code == 422


def test_validation_error_negative_price_and_short_title(client):
    res = client.post("/listings", json=make_payload(price_inr=-10, title="Hi"))
    assert res.status_code == 422


@pytest.mark.parametrize(
    "unit,expected_sqft",
    [
        (AreaUnit.SQ_FT, 1.0),
        (AreaUnit.SQ_M, 10.7639),
        (AreaUnit.ACRE, 43560.0),
        (AreaUnit.HECTARE, 107639.1),
        (AreaUnit.GUNTHA, 1089.0),
        (AreaUnit.CENT, 435.6),
    ],
)
def test_area_conversion_all_units(unit, expected_sqft):
    assert convert_to_sqft(1, unit) == expected_sqft


def test_patch_recalculates_area_sqft(client):
    created = client.post("/listings", json=make_payload()).json()
    res = client.patch(
        f"/listings/{created['id']}",
        json={"area_value": 1, "area_unit": "hectare"},
    )
    assert res.status_code == 200
    assert res.json()["area_sqft"] == 107639.1


def test_patch_submitted_listing_returns_409(client):
    created = client.post("/listings", json=make_payload()).json()
    client.post(f"/listings/{created['id']}/status", json={"status": "submitted"})
    res = client.patch(f"/listings/{created['id']}", json={"price_inr": 5000000})
    assert res.status_code == 409


def test_soft_delete_hides_listing_and_returns_404(client):
    created = client.post("/listings", json=make_payload()).json()
    del_res = client.delete(f"/listings/{created['id']}")
    assert del_res.status_code == 204
    assert client.get(f"/listings/{created['id']}").status_code == 404
    assert client.get("/listings").json()["total"] == 0


def test_missing_listing_returns_404(client):
    assert client.get("/listings/999").status_code == 404
    assert client.patch("/listings/999", json={"price_inr": 1000}).status_code == 404
    assert client.delete("/listings/999").status_code == 404
    assert client.post("/listings/999/status", json={"status": "submitted"}).status_code == 404


def test_status_workflow_all_allowed_transitions(client):
    listing_id = client.post("/listings", json=make_payload()).json()["id"]

    r1 = client.post(f"/listings/{listing_id}/status", json={"status": "submitted"})
    assert r1.status_code == 200 and r1.json()["status"] == "submitted"

    r2 = client.post(f"/listings/{listing_id}/status", json={"status": "rejected"})
    assert r2.status_code == 200 and r2.json()["status"] == "rejected"

    r3 = client.post(f"/listings/{listing_id}/status", json={"status": "draft"})
    assert r3.status_code == 200 and r3.json()["status"] == "draft"

    client.post(f"/listings/{listing_id}/status", json={"status": "submitted"})
    r4 = client.post(f"/listings/{listing_id}/status", json={"status": "verified"})
    assert r4.status_code == 200 and r4.json()["status"] == "verified"


def test_status_workflow_disallowed_transition_returns_409(client):
    listing_id = client.post("/listings", json=make_payload()).json()["id"]
    res = client.post(f"/listings/{listing_id}/status", json={"status": "verified"})
    assert res.status_code == 409


def test_filters_and_sorting(client):
    client.post("/listings", json=make_payload(state="Karnataka", price_inr=4500000))
    client.post(
        "/listings",
        json=make_payload(
            title="Corner residential plot in Pune",
            property_type="residential_plot",
            state="Maharashtra",
            district="Pune",
            locality="Hinjewadi",
            price_inr=9000000,
        ),
    )

    res = client.get("/listings", params={"state": "karnataka", "max_price": 5000000})
    assert res.status_code == 200
    assert res.json()["total"] == 1

    search_res = client.get("/listings", params={"q": "Hinjewadi"})
    assert search_res.status_code == 200
    assert search_res.json()["items"][0]["district"] == "Pune"


def test_pagination_limit_and_offset(client):
    for i in range(3):
        client.post("/listings", json=make_payload(price_inr=1000000 * (i + 1)))

    page = client.get("/listings", params={"sort": "price_asc", "limit": 2, "offset": 1})
    assert page.status_code == 200
    body = page.json()
    assert body["total"] == 3
    assert len(body["items"]) == 2
    assert body["items"][0]["price_inr"] == 2000000

    too_big = client.get("/listings", params={"limit": 51})
    assert too_big.status_code == 422


def test_csv_import_on_separate_db(tmp_path):
    engine = create_engine(f"sqlite:///{tmp_path / 'csv_test.db'}")
    Base.metadata.create_all(bind=engine)
    Session = sessionmaker(bind=engine)
    error_csv = tmp_path / "import_errors.csv"

    with Session() as db:
        imported, failed = import_listings_from_csv(
            PROJECT_ROOT / "sample_listings.csv",
            error_csv,
            db,
        )

    engine.dispose()
    assert imported == 24
    assert failed == 6
    assert error_csv.exists()


def test_consistent_json_error_format(client):
    not_found = client.get("/listings/999")
    assert not_found.status_code == 404
    assert not_found.json() == {
        "error": {
            "code": 404,
            "message": "Listing not found",
            "details": [],
        }
    }

    bad_input = client.post("/listings", json=make_payload(state="Atlantis"))
    assert bad_input.status_code == 422
    err_body = bad_input.json()["error"]
    assert err_body["code"] == 422
    assert err_body["message"] == "Validation failed"
    assert err_body["details"][0]["field"] == "body.state"