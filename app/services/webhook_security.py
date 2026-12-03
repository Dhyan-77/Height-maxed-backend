
import hashlib
import hmac


def verify_meta_signature(
    raw_body: bytes,
    signature_header: str | None,
    app_secret: str
) -> bool:

    if not signature_header or not signature_header.startswith("sha256="):
        return False

    expected_signature = hmac.new(
        app_secret.encode("utf-8"),
        raw_body,
        hashlib.sha256
    ).hexdigest()

    return hmac.compare_digest(
        f"sha256={expected_signature}",
        signature_header
    )
