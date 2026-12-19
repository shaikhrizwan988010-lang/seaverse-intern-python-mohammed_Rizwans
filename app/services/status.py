from app.models import ListingStatus

ALLOWED_TRANSITIONS: dict[ListingStatus, set[ListingStatus]] = {
    ListingStatus.DRAFT: {ListingStatus.SUBMITTED},
    ListingStatus.SUBMITTED: {ListingStatus.VERIFIED, ListingStatus.REJECTED},
    ListingStatus.VERIFIED: set(),
    ListingStatus.REJECTED: {ListingStatus.DRAFT},
}


class InvalidStatusTransitionError(Exception):
    pass


def validate_status_transition(
    current_status: ListingStatus,
    new_status: ListingStatus,
) -> None:
    allowed_next = ALLOWED_TRANSITIONS.get(current_status, set())
    if new_status not in allowed_next:
        raise InvalidStatusTransitionError(
            f"Cannot change status from {current_status.value} to {new_status.value}"
        )