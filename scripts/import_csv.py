
import csv
import logging
import sys
from pathlib import Path

from pydantic import ValidationError
from sqlalchemy.orm import Session

PROJECT_ROOT = Path(__file__).resolve().parent.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.database import Base, SessionLocal, engine
from app.models import Listing, ListingStatus
from app.schemas import ListingCreate
from app.services.area import convert_to_sqft


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)

logger = logging.getLogger(__name__)


def import_listings_from_csv(
    csv_path: Path,
    error_path: Path,
    db: Session,
) -> tuple[int, int]:

    imported_count = 0
    errors: list[list[str | int]] = []

    with csv_path.open("r", newline="", encoding="utf-8") as infile:
        reader = csv.DictReader(infile)

        for row_number, raw_row in enumerate(reader, start=2):

            cleaned_row = {
                key: (value if value != "" else None)
                for key, value in raw_row.items()
            }

            try:
                payload = ListingCreate(**cleaned_row)

            except ValidationError as exc:

                for err in exc.errors():
                    column = str(err["loc"][0]) if err["loc"] else "row"
                    reason = err["msg"]

                    errors.append([row_number, column, reason])

                    logger.warning(
                        "Row %d failed (%s): %s",
                        row_number,
                        column,
                        reason,
                    )

                continue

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
            imported_count += 1

    db.commit()

    with error_path.open("w", newline="", encoding="utf-8") as errfile:
        writer = csv.writer(errfile)

        writer.writerow(["row_number", "column", "reason"])
        writer.writerows(errors)

    logger.info("%d imported, %d failed", imported_count, len(errors))

    return imported_count, len(errors)


def main() -> None:

    Base.metadata.create_all(bind=engine)

    csv_path = PROJECT_ROOT / "sample_listings.csv"
    error_path = PROJECT_ROOT / "import_errors.csv"

    db = SessionLocal()

    try:
        import_listings_from_csv(csv_path, error_path, db)

    finally:
        db.close()


if __name__ == "__main__":
    main()
