from datetime import datetime
from pydantic import BaseModel,ConfigDict,Field,field_validator
from app.models import AreaUnit,ListingStatus,PropertyType,Listing
from app.data.states import STATE_LOOKUP


#checking state is valid

def normalize_state(value:str)->str:
    cleaned = STATE_LOOKUP.get(value.lower())
    if cleaned is None:
        raise ValueError(f"Invalid state name {value}")
    return cleaned

#appropraite phone number format

def normalize_phone(value:str)->str:
    cleaned =value.replace(" ","")
    if cleaned.startswith("+91"):
        cleaned =cleaned[3:]
    if len(cleaned) !=10 or not cleaned.isdigit():
        raise ValueError("owner_phone must be a 10-digit Indian mobile number")
    if cleaned[0] not in ("6","7","8","9"):
        raise ValueError("Phone number must start with 6,7,8 or 9")
    return cleaned

def mask_phone(phone: str)->str:
    return "******" + phone[-4:]

class ListingCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    title: str = Field(min_length=5, max_length=120)
    property_type: PropertyType
    state: str
    district: str = Field(min_length=2, max_length=60)
    locality: str | None = Field(default=None, max_length=120)
    survey_number: str | None = Field(default=None, max_length=30)
    area_value: float = Field(gt=0)
    area_unit: AreaUnit
    price_inr: int = Field(gt=0)
    owner_name: str = Field(min_length=2, max_length=80)
    owner_phone: str
    @field_validator("state")
    @classmethod
    def validate_state(cls,value:str) ->str:
        return normalize_state(value)
    @field_validator("owner_phone")
    @classmethod
    def validate_phone(cls,value:str) ->str:
        return normalize_phone(value)

class ListingUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    title: str | None = Field(default=None, min_length=5, max_length=120)
    property_type: PropertyType | None = None
    state: str | None = None
    district: str | None = Field(default=None, min_length=2, max_length=60)
    locality: str | None = Field(default=None, max_length=120)
    survey_number: str | None = Field(default=None, max_length=30)
    area_value: float | None = Field(default=None, gt=0)
    area_unit: AreaUnit | None = None
    price_inr: int | None = Field(default=None, gt=0)
    owner_name: str | None = Field(default=None, min_length=2, max_length=80)
    owner_phone: str | None = None
    @field_validator("state")
    @classmethod
    def validate_state(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return normalize_state(value)

    @field_validator("owner_phone")
    @classmethod
    def validate_phone(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return normalize_phone(value)

class ListingPut(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    title: str = Field(min_length=5, max_length=120)
    property_type: PropertyType
    state: str
    district: str = Field(min_length=2, max_length=60)
    locality: str | None = Field(default=None, max_length=120)
    survey_number: str | None = Field(default=None, max_length=30)
    area_value: float = Field(gt=0)
    area_unit: AreaUnit
    price_inr: int = Field(gt=0)
    owner_name: str = Field(min_length=2, max_length=80)
    owner_phone: str

    @field_validator("state")
    @classmethod
    def validate_state(cls, value: str) -> str:
        return normalize_state(value)

    @field_validator("owner_phone")
    @classmethod
    def validate_phone(cls, value: str) -> str:
        return normalize_phone(value)
        
class ListingStatusUpdate(BaseModel):
    status: ListingStatus
    
class ListingPublic(BaseModel):
    id: int
    title: str
    property_type: PropertyType
    state: str
    district: str
    locality: str | None
    survey_number: str | None
    area_value: float
    area_unit: AreaUnit
    area_sqft: float
    price_inr: int
    price_per_sqft: float
    owner_name: str
    owner_phone_masked: str
    status: ListingStatus
    created_at: datetime
    updated_at: datetime

    @classmethod
    def from_listing(cls, listing: Listing) -> "ListingPublic":
        price_per_sqft = round(listing.price_inr / listing.area_sqft, 2)
        return cls(
            id=listing.id,
            title=listing.title,
            property_type=listing.property_type,
            state=listing.state,
            district=listing.district,
            locality=listing.locality,
            survey_number=listing.survey_number,
            area_value=listing.area_value,
            area_unit=listing.area_unit,
            area_sqft=listing.area_sqft,
            price_inr=listing.price_inr,
            price_per_sqft=price_per_sqft,
            owner_name=listing.owner_name,
            owner_phone_masked=mask_phone(listing.owner_phone),
            status=listing.status,
            created_at=listing.created_at,
            updated_at=listing.updated_at,
        )

class ListingListResponse(BaseModel):
    total: int
    limit: int
    offset: int
    items: list[ListingPublic]