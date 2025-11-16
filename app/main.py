from fastapi import FastAPI
from contextlib import asynccontextmanager
from scalar_fastapi import get_scalar_api_reference

from app.account.routers import router as account_router
from app.db.config import create_tables
from app.testing_api import router as testing_router




@asynccontextmanager 
async def lifespan(app: FastAPI):
    create_tables()
    yield




app = FastAPI(lifespan=lifespan)



app.include_router(account_router)
app.include_router(testing_router)

