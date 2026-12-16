
from datetime import datetime, timezone
from enum import StrEnum

from sqlalchemy import (
    Boolean,
    DateTime,
    Float,
    Integer,
    String,
    Enum as SAEnum,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


# 1. Property types
class PropertyType(StrEnum):
    AGRICULTURAL_LAND = "agricultural_land"
    RESIDENTIAL_PLOT = "residential_plot"
    COMMERCIAL_PLOT = "commercial_plot"
    HOUSE = "house"
    APARTMENT = "apartment"


# 2. Area measurement units
class AreaUnit(StrEnum):
    SQ_FT = "sq_ft"
    SQ_M = "sq_m"
    ACRE = "acre"
    HECTARE = "hectare"
    GUNTHA = "guntha"
    CENT = "cent"


# 3. Listing statuses
class ListingStatus(StrEnum):
    DRAFT = "draft"
    SUBMITTED = "submitted"
    VERIFIED = "verified"
    REJECTED = "rejected"


# 4. Helper function to get enum string values
def enum_values(enum_class):
    return [item.value for item in enum_class]


# 5. Function to get current UTC time
def utc_now():
    return datetime.now(timezone.utc)


# 6. Listing database model
class Listing(Base):

    __tablename__ = "listings"

    # Unique listing ID
    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True
    )

    # Property information
    title: Mapped[str] = mapped_column(
        String(120),
        nullable=False
    )
    property_type: Mapped[PropertyType] = mapped_column(
        SAEnum(
            PropertyType,
            native_enum=False,
            values_callable=enum_values
        ),
        nullable=False
    )

    state: Mapped[str] = mapped_column(
        String(80),
        nullable=False
    )

    district: Mapped[str] = mapped_column(
        String(60),
        nullable=False
    )

    locality: Mapped[str | None] = mapped_column(
        String(120),
        nullable=True
    )


    survey_number: Mapped[str | None] = mapped_column(
        String(30),
        nullable=True
    )

    # Property area information
    area_value: Mapped[float] = mapped_column(
        Float,
        nullable=False
    )

    area_unit: Mapped[AreaUnit] = mapped_column(
        SAEnum(
            AreaUnit,
            native_enum=False,
            values_callable=enum_values
        ),
        nullable=False
    )

    area_sqft: Mapped[float] = mapped_column(
        Float,
        nullable=False
    )

    # Property price
    price_inr: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    # Owner information
    owner_name: Mapped[str] = mapped_column(
        String(80),
        nullable=False
    )

    owner_phone: Mapped[str] = mapped_column(
        String(15),
        nullable=False
    )

    # Listing management
    status: Mapped[ListingStatus] = mapped_column(
        SAEnum(
            ListingStatus,
            native_enum=False,
            values_callable=enum_values
        ),
        default=ListingStatus.DRAFT,
        nullable=False
    )

    is_deleted: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False
    )

    # Date and time information
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        nullable=False
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        onupdate=utc_now,
        nullable=False
    )
