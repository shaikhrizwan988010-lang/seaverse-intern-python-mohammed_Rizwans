from fastapi import APIRouter,Depends,HTTPException,status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Listing,ListingStatus
from app.schemas import ListingCreate,ListingPublic,ListingStatusUpdate,ListingUpdate
from app.services.area import convert_to_sqft
from app.services.status import (
    InvalidStatusTransitionError,
    validate_status_transition,
)

router = APIRouter(prefix="/listings",tags=["Listings"])

@router.post("",response_model=ListingPublic,status_code=status.HTTP_201_CREATED)
def create_listing(payload:ListingCreate,db:Session=Depends(get_db)):
    area_sqft = convert_to_sqft(payload.area_value, payload.area_unit)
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

@router.get("/{listing_id}", response_model=ListingPublic)
def get_listing(listing_id: int, db: Session = Depends(get_db)):
    listing = get_active_listing_or_404(db, listing_id)
    return ListingPublic.from_listing(listing)


def get_active_listing_or_404(db: Session, listing_id: int) -> Listing:
    listing = db.get(Listing, listing_id)
    if listing is None or listing.is_deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Listing not found",
        )
    return listing


@router.patch("/{listing_id}", response_model=ListingPublic)
def update_listing(
    listing_id: int,
    payload: ListingUpdate,
    db: Session = Depends(get_db),
):
    listing = get_active_listing_or_404(db, listing_id)
    if listing.status not in (ListingStatus.DRAFT, ListingStatus.REJECTED):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Only draft or rejected listings can be edited",
        )

    updates = payload.model_dump(exclude_unset=True)
    for field, value in updates.items():
        setattr(listing, field, value)

    if "area_value" in updates or "area_unit" in updates:
        listing.area_sqft = convert_to_sqft(listing.area_value, listing.area_unit)

    db.commit()
    db.refresh(listing)
    return ListingPublic.from_listing(listing)


@router.delete("/{listing_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_listing(listing_id: int, db: Session = Depends(get_db)):
    listing = get_active_listing_or_404(db, listing_id)
    listing.is_deleted = True
    db.commit()
    return None


@router.post("/{listing_id}/status", response_model=ListingPublic)
def change_listing_status(
    listing_id: int,
    payload: ListingStatusUpdate,
    db: Session = Depends(get_db),
):
    listing = get_active_listing_or_404(db, listing_id)
    try:
        validate_status_transition(listing.status, payload.status)
    except InvalidStatusTransitionError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        )

    listing.status = payload.status
    db.commit()
    db.refresh(listing)
    return ListingPublic.from_listing(listing)