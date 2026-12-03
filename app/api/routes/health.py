from fastapi import APIRouter

router = APIRouter()


@router.get("/health")

def checkhealth():
    return {
          "status": "success",
        "message": "HeightMax Automation backend is running!"
    }