
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes.health import router as healthrouter
from app.api.routes.instagram import router as instagramrouter
from app.api.routes.payment import router as paymentrouter


app = FastAPI(
    title="HeightMax Automation",
    description="Instagram comment-to-DM automation backend",
    version="1.0.0"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "https://heightmaxed.netlify.app"
    ],
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)

# API routes
app.include_router(healthrouter, prefix="/api")
app.include_router(instagramrouter, prefix="/api/webhooks/instagram")
app.include_router(paymentrouter, prefix="/api/payments")
