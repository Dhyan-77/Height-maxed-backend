from fastapi  import FastAPI

from app.api.routes.health import router as healthrouter
from app.api.routes.instagram import router as instagramrouter

from fastapi.middleware.cors import CORSMiddleware
from app.api.routes.payment import router as paymentrouter

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "https://heightmaxed.netlify.app"],
    allow_methods=["POST", "GET"],
    allow_headers=["Content-Type"],
)
app.include_router(paymentrouter, prefix="/api/payments")


app = FastAPI(
    title="HeightMax Automation",
    description="Instagram comment-to-DM automation backend",
    version="1.0.0"
)

app.include_router(healthrouter,  prefix="/api")

app.include_router(instagramrouter,prefix="/api/webhooks/instagram")
