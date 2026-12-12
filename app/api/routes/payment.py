
"""Payment routes, mounted at /api/payments in app/main.py."""
import json
import logging
from typing import Optional

import razorpay
from fastapi import APIRouter, Header, HTTPException, Request
from fastapi.concurrency import run_in_threadpool
from pydantic import BaseModel, EmailStr

from app.core.config import settings
from app.services.fulfilment import fulfil_order
from app.services.razorpay_service import create_order, razorpay_client

logger = logging.getLogger(__name__)

router = APIRouter(tags=["payments"])


class PriceResponse(BaseModel):
    amount: int  # paise
    currency: str


class CreateOrderRequest(BaseModel):
    customer_email: EmailStr


class CreateOrderResponse(BaseModel):
    order_id: str
    amount: int
    currency: str
    key_id: str


class VerifyRequest(BaseModel):
    razorpay_order_id: str
    razorpay_payment_id: str
    razorpay_signature: str


@router.get("/price", response_model=PriceResponse)
def get_price() -> PriceResponse:
    """Lets the frontend show the real price before an order exists."""
    return PriceResponse(
        amount=settings.product_price_paise, currency=settings.product_currency
    )


@router.post("/create-order", response_model=CreateOrderResponse)
def create_payment_order(payload: CreateOrderRequest) -> CreateOrderResponse:
    try:
        order = create_order(str(payload.customer_email))
    except Exception:
        logger.exception("Razorpay order creation failed")
        raise HTTPException(
            status_code=502, detail="Unable to create payment order. Please try again."
        )

    return CreateOrderResponse(
        order_id=order["id"],
        amount=order["amount"],
        currency=order["currency"],
        key_id=settings.razorpay_key_id,  # public key only, never the secret
    )


@router.post("/verify")
def verify_payment(p: VerifyRequest) -> dict:
    try:
        razorpay_client.utility.verify_payment_signature(
            {
                "razorpay_order_id": p.razorpay_order_id,
                "razorpay_payment_id": p.razorpay_payment_id,
                "razorpay_signature": p.razorpay_signature,
            }
        )
    except razorpay.errors.SignatureVerificationError:
        raise HTTPException(status_code=400, detail="Payment verification failed")

    try:
        fulfil_order(p.razorpay_order_id, p.razorpay_payment_id)
    except Exception:
        # Payment is genuine; the webhook will retry delivery. Don't fail the buyer's request.
        logger.exception("Fulfilment after /verify failed for %s", p.razorpay_order_id)

    return {"status": "verified"}


@router.post("/webhook")
async def razorpay_webhook(
    request: Request,
    x_razorpay_signature: Optional[str] = Header(default=None),
) -> dict:
    """payment.captured → deliver, even if the buyer closed the tab before /verify ran."""
    raw_body = await request.body()  # raw bytes: re-serialised JSON would break the HMAC

    if not x_razorpay_signature:
        raise HTTPException(status_code=400, detail="Missing signature")
    try:
        razorpay_client.utility.verify_webhook_signature(
            raw_body.decode("utf-8"),
            x_razorpay_signature,
            settings.razorpay_webhook_secret,
        )
    except razorpay.errors.SignatureVerificationError:
        raise HTTPException(status_code=400, detail="Invalid signature")

    event = json.loads(raw_body)
    if event.get("event") == "payment.captured":
        payment = event["payload"]["payment"]["entity"]
        # Sync Razorpay/email calls run off the event loop. Raises on failure → non-2xx → Razorpay retries the webhook.
        await run_in_threadpool(fulfil_order, payment["order_id"], payment["id"])

    return {"status": "ok"}