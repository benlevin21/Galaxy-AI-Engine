from fastapi import APIRouter

router = APIRouter()


@router.get("/gbp")
def gbp():
    return {
        "service": "gbp",
        "status": "coming soon"
    }