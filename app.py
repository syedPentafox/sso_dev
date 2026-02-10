from fastapi import FastAPI
from contextlib import asynccontextmanager
from database_toolkit.db_utility import init_pipeline
from database_toolkit.orm_models.orm_models import User, Role
from routers import auth_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize DB tables
    await init_pipeline()
    yield

app = FastAPI(title="SSO Auth Backend", lifespan=lifespan)
app.include_router(auth_router.router)

@app.get("/")
async def root():
    return {"message": "Hello World"}
