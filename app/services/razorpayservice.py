"""Razorpay client + order creation.

Renamed from razorpay.py so it no longer collides with the `razorpay` pip package.
"""
from typing import Optional

import razorpay

from app.core.config import settings

razorpay_client = razorpay.Client(
    auth=(settings.razorpay_key_id, settings.razorpay_key_secret)
)


def create_order(customer_email: str) -> dict:
    """Create a Razorpay order. The price comes from settings, never from the client."""
    return razorpay_client.order.create(
        {
            "amount": settings.product_price_paise,
            "currency": settings.product_currency,
            "payment_capture": 1,
            "notes": {
                "customer_email": customer_email,
                "product": "height-physique-guide",
            },
        }
    )


def get_order_email(order_id: str) -> Optional[str]:
    """Read the email stored in the order's notes (source of truth for delivery)."""
    order = razorpay_client.order.fetch(order_id)
    return (order.get("notes") or {}).get("customer_email")