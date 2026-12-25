
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Listing, ListingStatus, PropertyType
from app.schemas import (
    ListingCreate,
    ListingPublic,
    ListingStatusUpdate,
    ListingUpdate,
    ListingListResponse,
    ListingPut,
)
from app.services.area import convert_to_sqft
from app.services.status import (
    InvalidStatusTransitionError,
    validate_status_transition,
)


router = APIRouter(prefix="/listings", tags=["Listings"])


# Sorting options
SORT_OPTIONS = {
    "price_asc": Listing.price_inr.asc(),
    "price_desc": Listing.price_inr.desc(),
    "newest": Listing.created_at.desc(),
    "area_desc": Listing.area_sqft.desc(),
}


# CREATE LISTING
@router.post( "",response_model=ListingPublic,status_code=status.HTTP_201_CREATED,)
def create_listing(
    payload: ListingCreate,
    db: Session = Depends(get_db),
):
    area_sqft = convert_to_sqft(
        payload.area_value,
        payload.area_unit,
    )

    listing = Listing(
        title=payload.title,
        property_type=payload.property_type,
        state=payload.state,
        district=payload.district,
        locality=payload.locality,
        survey_number=payload.survey_number,
        area_value=payload.area_value,
        area_unit=payload.area_unit,
        area_sqft=area_sqft,
        price_inr=payload.price_inr,
        owner_name=payload.owner_name,
        owner_phone=payload.owner_phone,
        status=ListingStatus.DRAFT,
    )

    db.add(listing)
    db.commit()
    db.refresh(listing)

    return ListingPublic.from_listing(listing)


# LIST LISTINGS WITH FILTERING, SEARCH, SORTING AND PAGINATION
@router.get("", response_model=ListingListResponse)
def list_listings(
    state: str | None = None,
    district: str | None = None,
    property_type: PropertyType | None = None,
    status_filter: ListingStatus | None = Query(
        default=None,
        alias="status",
    ),
    min_price: int | None = Query(default=None, ge=0),
    max_price: int | None = Query(default=None, ge=0),
    min_area_sqft: float | None = Query(default=None, ge=0),
    max_area_sqft: float | None = Query(default=None, ge=0),
    q: str | None = None,
    sort: Literal[
        "price_asc",
        "price_desc",
        "newest",
        "area_desc",
    ] = "newest",
    limit: int = Query(default=20, ge=1, le=50),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):
    filters = [Listing.is_deleted.is_(False)]

    if state:
        filters.append(
            func.lower(Listing.state) == state.strip().lower()
        )

    if district:
        filters.append(
            func.lower(Listing.district) == district.strip().lower()
        )

    if property_type is not None:
        filters.append(Listing.property_type == property_type)

    if status_filter is not None:
        filters.append(Listing.status == status_filter)

    if min_price is not None:
        filters.append(Listing.price_inr >= min_price)

    if max_price is not None:
        filters.append(Listing.price_inr <= max_price)

    if min_area_sqft is not None:
        filters.append(Listing.area_sqft >= min_area_sqft)

    if max_area_sqft is not None:
        filters.append(Listing.area_sqft <= max_area_sqft)

    if q and q.strip():
        pattern = f"%{q.strip()}%"
        filters.append(
            or_(
                Listing.title.ilike(pattern),
                Listing.locality.ilike(pattern),
            )
        )

    # Count matching listings
    count_stmt = (
        select(func.count())
        .select_from(Listing)
        .where(*filters)
    )

    total = db.scalar(count_stmt) or 0

    # Fetch matching listings
    items_stmt = (
        select(Listing)
        .where(*filters)
        .order_by(
            SORT_OPTIONS[sort],
            Listing.id.desc(),
        )
        .limit(limit)
        .offset(offset)
    )

    listings = db.scalars(items_stmt).all()

    return ListingListResponse(
        total=total,
        limit=limit,
        offset=offset,
        items=[
            ListingPublic.from_listing(item)
            for item in listings
        ],
    )


@router.get("/get_all_records", response_model=list[ListingPublic])
def get_all_records(db: Session = Depends(get_db)):
    get_all = db.scalars(select(Listing)).all()
    return [ListingPublic.from_listing(item) for item in get_all]

@router.get("/deleted", response_model=list[ListingPublic], status_code=status.HTTP_200_OK)
def get_deleted_listings(db: Session = Depends(get_db)):
    listings = db.scalars(
        select(Listing).where(Listing.is_deleted.is_(True))
    ).all()
    return [ListingPublic.from_listing(item) for item in listings]





# GET SINGLE LISTING
@router.get("/{listing_id}", response_model=ListingPublic)
def get_listing(
    listing_id: int,
    db: Session = Depends(get_db),
):
    listing = get_active_listing_or_404(db, listing_id)

    return ListingPublic.from_listing(listing)


# COMMON HELPER FUNCTION
def get_active_listing_or_404(
    db: Session,
    listing_id: int,
) -> Listing:
    listing = db.get(Listing, listing_id)

    if listing is None or listing.is_deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Listing not found",
        )

    return listing

@router.put(
    "/{listing_id}",
    response_model=ListingPublic,
    status_code=status.HTTP_200_OK
)
def replace_listing(
    listing_id: int,
    payload: ListingPut,
    db: Session = Depends(get_db)
):
    listing = get_active_listing_or_404(db, listing_id)

    if listing.status not in {
        ListingStatus.DRAFT,
        ListingStatus.REJECTED
    }:
        raise HTTPException(
            status_code=409,
            detail="Only draft or rejected listings can be updated"
        )

    update_data = payload.model_dump()

    for key, value in update_data.items():
        setattr(listing, key, value)

    listing.area_sqft = convert_to_sqft(
        listing.area_value,
        listing.area_unit
    )

    db.commit()
    db.refresh(listing)

    return ListingPublic.from_listing(listing)

# UPDATE LISTING
@router.patch("/{listing_id}", response_model=ListingPublic)
def update_listing(
    listing_id: int,
    payload: ListingUpdate,
    db: Session = Depends(get_db),
):
    listing = get_active_listing_or_404(db, listing_id)

    if listing.status not in (
        ListingStatus.DRAFT,
        ListingStatus.REJECTED,
    ):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Only draft or rejected listings can be edited",
        )

    updates = payload.model_dump(exclude_unset=True)

    for field, value in updates.items():
        setattr(listing, field, value)

    if "area_value" in updates or "area_unit" in updates:
        listing.area_sqft = convert_to_sqft(
            listing.area_value,
            listing.area_unit,
        )

    db.commit()
    db.refresh(listing)

    return ListingPublic.from_listing(listing)


# DELETE LISTING (SOFT DELETE)
@router.delete(
    "/{listing_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_listing(
    listing_id: int,
    db: Session = Depends(get_db),
):
    listing = get_active_listing_or_404(db, listing_id)

    listing.is_deleted = True

    db.commit()

    return None


# CHANGE LISTING STATUS
@router.post(
    "/{listing_id}/status",
    response_model=ListingPublic,
)
def change_listing_status(
    listing_id: int,
    payload: ListingStatusUpdate,
    db: Session = Depends(get_db),
):
    listing = get_active_listing_or_404(db, listing_id)

    try:
        validate_status_transition(
            listing.status,
            payload.status,
        )

    except InvalidStatusTransitionError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        )

    listing.status = payload.status

    db.commit()
    db.refresh(listing)

    return ListingPublic.from_listing(listing)
