from fastapi import FastAPI

from app.api.routes import api_router
from app.db.base import Base
from app.db.session import engine

app = FastAPI()

# Create tables on startup for the current project setup.
Base.metadata.create_all(bind=engine)

app.include_router(api_router)


@app.get("/")
def root():
    return {"message": "SmartStore AI Running"}
