from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database.database import Base, engine
from app.routers.coffee_router import router


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(engine)
    yield


app = FastAPI(title="Coffee Shop API", lifespan=lifespan)
app.include_router(router)
