import httpx

from app.core.config import settings


async def send_private_reply(comment_id: str, message: str):

    url = (
        f"https://graph.facebook.com/v27.0/"
        f"{settings.instagram_user_id}/messages"
    )

    payload = {
        "recipient": {
            "comment_id": comment_id
        },
        "message": {
            "text": message
        }
    }

    async with httpx.AsyncClient() as client:
        response = await client.post(
            url,
            json=payload,
            headers={
                "Authorization": f"Bearer {settings.instagram_access_token}"
            }
        )

    try:
        response.raise_for_status()

    except httpx.HTTPStatusError:
        print("Instagram API error:", response.text)
        raise

    return response.json()


    