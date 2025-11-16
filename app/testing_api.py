from fastapi import APIRouter, FastAPI
from scalar_fastapi import get_scalar_api_reference

app = FastAPI()
router = APIRouter()


# API TESTING 
@router.get("/scalar", include_in_schema=False)
def get_scalar():
    return get_scalar_api_reference(
        openapi_url=app.openapi_url,
        title="API TESTING"
    )