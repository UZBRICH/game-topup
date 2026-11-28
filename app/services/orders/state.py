from app.core.errors import DomainError
from app.models.enums import OrderStatus
TRANSITIONS={OrderStatus.CREATED:{OrderStatus.AWAITING_PAYMENT,OrderStatus.CANCELLED},OrderStatus.AWAITING_PAYMENT:{OrderStatus.PAID,OrderStatus.FAILED,OrderStatus.CANCELLED},OrderStatus.PAID:{OrderStatus.PROCESSING,OrderStatus.REFUND_PENDING,OrderStatus.REVIEW_REQUIRED},OrderStatus.PROCESSING:{OrderStatus.COMPLETED,OrderStatus.FAILED,OrderStatus.REVIEW_REQUIRED},OrderStatus.FAILED:{OrderStatus.REFUND_PENDING},OrderStatus.REVIEW_REQUIRED:{OrderStatus.REFUND_PENDING,OrderStatus.PROCESSING},OrderStatus.REFUND_PENDING:{OrderStatus.REFUNDED},OrderStatus.COMPLETED:{OrderStatus.REFUND_PENDING},OrderStatus.CANCELLED:set(),OrderStatus.REFUNDED:set()}
def validate_order_transition(current:str,target:str)->None:
    try: allowed=TRANSITIONS[OrderStatus(current)]; nxt=OrderStatus(target)
    except ValueError as exc: raise DomainError('invalid_order_status','Unknown order status') from exc
    if nxt not in allowed: raise DomainError('invalid_order_transition',f'Cannot move order from {current} to {target}')
