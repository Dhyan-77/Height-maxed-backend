from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    instagram_webhook_verify_token: str
    instagram_access_token: str
    instagram_user_id: str
    meta_app_secret: str
    razorpay_key_id:str
    razorpay_key_secret:str
    razorpay_webhook_secret: str
    product_price_paise: int = 100   # set the real price via PRODUCT_PRICE_PAISE
    product_currency: str = "INR"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8"
    )


settings = Settings()
