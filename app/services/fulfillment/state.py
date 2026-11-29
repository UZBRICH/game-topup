from app.core.errors import DomainError
from app.models.enums import FulfillmentStatus
TRANSITIONS={FulfillmentStatus.QUEUED:{FulfillmentStatus.SUBMITTED},FulfillmentStatus.SUBMITTED:{FulfillmentStatus.PROCESSING,FulfillmentStatus.SUCCEEDED,FulfillmentStatus.FAILED,FulfillmentStatus.UNKNOWN},FulfillmentStatus.PROCESSING:{FulfillmentStatus.SUCCEEDED,FulfillmentStatus.FAILED,FulfillmentStatus.UNKNOWN},FulfillmentStatus.UNKNOWN:{FulfillmentStatus.SUCCEEDED,FulfillmentStatus.FAILED,FulfillmentStatus.REVIEW_REQUIRED},FulfillmentStatus.SUCCEEDED:set(),FulfillmentStatus.FAILED:set(),FulfillmentStatus.REVIEW_REQUIRED:set()}
def validate_fulfillment_transition(current:str,target:str)->None:
    try: allowed=TRANSITIONS[FulfillmentStatus(current)]; nxt=FulfillmentStatus(target)
    except ValueError as exc: raise DomainError('invalid_fulfillment_status','Unknown fulfillment status') from exc
    if nxt not in allowed: raise DomainError('invalid_fulfillment_transition',f'Cannot move fulfillment from {current} to {target}')
