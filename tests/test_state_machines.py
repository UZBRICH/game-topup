import pytest
from app.core.errors import DomainError
from app.services.orders.state import validate_order_transition
from app.services.payments.state import validate_payment_transition
from app.services.fulfillment.state import validate_fulfillment_transition
def test_order_valid(): validate_order_transition('created','awaiting_payment')
def test_order_invalid():
    with pytest.raises(DomainError): validate_order_transition('completed','processing')
def test_duplicate_capture_review(): validate_payment_transition('succeeded','duplicate_capture_review')
def test_unknown_fulfillment_not_resubmitted():
    with pytest.raises(DomainError): validate_fulfillment_transition('unknown','submitted')
