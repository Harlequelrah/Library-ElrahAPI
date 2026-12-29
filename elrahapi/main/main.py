from contextlib import asynccontextmanager

from elrahapi.middleware.error_middleware import ErrorHandlingMiddleware

# from myapp.router import myapp_router
from app.settings.config.database_config import database_manager
from fastapi import FastAPI


@asynccontextmanager
async def lifespan():
    database_manager.create_table()
    yield


app = FastAPI(root_path="/api",lifespan=lifespan)


@app.get("/")
async def hello():
    return {"message": "hello"}


# app.include_router(myapp_router)
app.add_middleware(
    ErrorHandlingMiddleware,
)
