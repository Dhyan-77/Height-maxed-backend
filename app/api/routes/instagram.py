
from fastapi import APIRouter, Query, HTTPException,Request
from fastapi.responses import PlainTextResponse
import re
from app.services.instagram_api import send_private_reply
from app.core.config import settings
import json
from app.services.webhook_security import verify_meta_signature
router = APIRouter()


@router.get("")
async def verify_webhook(
    mode: str | None = Query(default=None, alias="hub.mode"),
    token: str | None = Query(default=None, alias="hub.verify_token"),
    challenge: str | None = Query(default=None, alias="hub.challenge")
):
    if (
        mode == "subscribe"
        and token == settings.instagram_webhook_verify_token
        and challenge is not None
    ):
        return PlainTextResponse(content=challenge)

    raise HTTPException(
        status_code=403,
        detail="Webhook verification failed"
    )



@router.post("")
async def receive_instagram_event(request: Request):

    # 1. Read the original request body
    raw_body = await request.body()

    # 2. Get Meta's signature from the request headers
    signature = request.headers.get("X-Hub-Signature-256")

    # 3. Verify the signature before processing anything
    is_valid = verify_meta_signature(
        raw_body=raw_body,
        signature_header=signature,
        app_secret=settings.meta_app_secret
    )

    if not is_valid:
        raise HTTPException(
            status_code=401,
            detail="Invalid webhook signature"
        )

    # 4. Parse JSON only after signature verification
    try:
        data = json.loads(raw_body)
    except (json.JSONDecodeError, UnicodeDecodeError):
        raise HTTPException(
            status_code=400,
            detail="Invalid JSON payload"
        )

    # 5. Process Instagram comments
    for entry in data.get("entry", []):
        for change in entry.get("changes", []):

            if change.get("field") == "comments":

                comment = change.get("value", {})

                comment_id = comment.get("id")
                comment_text = comment.get("text", "")
                username = comment.get("from", {}).get("username")

                print("Comment ID:", comment_id)
                print("Comment:", comment_text)
                print("Username:", username)

                if re.search(r"\bHEIGHT\b", comment_text, re.IGNORECASE):
                    print("KEYWORD MATCHED!")

                    if comment_id:
                        result = await send_private_reply(
                            comment_id=comment_id,
                            message= "Hey! Thanks for your interest in Height Max! 💪\n\n"
        "Here's your guide, as promised. "
        "👆 TAP THE WEBSITE LINK ABOVE TO ACCESS YOUR GUIDE Enjoy! 🚀 ⬇️\n\n"
        "https://heightmaxed.netlify.app/"
                        )

                        print("Instagram API response:", result)

                else:
                    print("No keyword found. Ignoring comment.")

    return {"status": "success"}
