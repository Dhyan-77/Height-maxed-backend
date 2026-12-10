"""Order fulfilment: mark paid + email the PDF.

Called from BOTH /verify and the payment.captured webhook, so it must be idempotent:
the same order will usually arrive twice. Until there is a database, the in-memory set
below only dedupes within one process; replace it with a DB table that has a UNIQUE
constraint on razorpay_order_id before going live.
"""
import logging
from typing import Optional

from app.services.razorpay_service import get_order_email

logger = logging.getLogger(__name__)

_fulfilled_orders: set[str] = set()  # TODO: replace with a DB table (unique order_id)


def fulfil_order(order_id: str, payment_id: str, email: Optional[str] = None) -> None:
    if order_id in _fulfilled_orders:
        logger.info("Order %s already fulfilled, skipping", order_id)
        return

    recipient = email or get_order_email(order_id)
    if not recipient:
        logger.error("Order %s has no customer_email in notes; cannot deliver", order_id)
        return

    # TODO: send the PDF (signed download link or attachment) to `recipient`.
    logger.info("Fulfilling order %s (payment %s) for %s", order_id, payment_id, recipient)

    _fulfilled_orders.add(order_id)