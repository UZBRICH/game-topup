from app.core.errors import DomainError
from app.models.enums import PaymentStatus
TRANSITIONS={PaymentStatus.PENDING:{PaymentStatus.SUCCEEDED,PaymentStatus.FAILED,PaymentStatus.CANCELLED},PaymentStatus.SUCCEEDED:{PaymentStatus.PARTIALLY_REFUNDED,PaymentStatus.REFUNDED,PaymentStatus.DUPLICATE_CAPTURE_REVIEW},PaymentStatus.PARTIALLY_REFUNDED:{PaymentStatus.PARTIALLY_REFUNDED,PaymentStatus.REFUNDED},PaymentStatus.DUPLICATE_CAPTURE_REVIEW:{PaymentStatus.REFUNDED},PaymentStatus.FAILED:set(),PaymentStatus.CANCELLED:set(),PaymentStatus.REFUNDED:set()}
def validate_payment_transition(current:str,target:str)->None:
    try: allowed=TRANSITIONS[PaymentStatus(current)]; nxt=PaymentStatus(target)
    except ValueError as exc: raise DomainError('invalid_payment_status','Unknown payment status') from exc
    if nxt not in allowed: raise DomainError('invalid_payment_transition',f'Cannot move payment from {current} to {target}')
