from enum import StrEnum
class OrderStatus(StrEnum):
    CREATED='created'; AWAITING_PAYMENT='awaiting_payment'; PAID='paid'; PROCESSING='processing'; COMPLETED='completed'; FAILED='failed'; CANCELLED='cancelled'; REFUND_PENDING='refund_pending'; REFUNDED='refunded'; REVIEW_REQUIRED='review_required'
class PaymentStatus(StrEnum):
    PENDING='pending'; SUCCEEDED='succeeded'; FAILED='failed'; CANCELLED='cancelled'; DUPLICATE_CAPTURE_REVIEW='duplicate_capture_review'; PARTIALLY_REFUNDED='partially_refunded'; REFUNDED='refunded'
class FulfillmentStatus(StrEnum):
    QUEUED='queued'; SUBMITTED='submitted'; PROCESSING='processing'; SUCCEEDED='succeeded'; FAILED='failed'; UNKNOWN='unknown'; REVIEW_REQUIRED='review_required'
