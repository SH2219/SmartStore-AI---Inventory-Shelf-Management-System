from fastapi import FastAPI

from app.api.routes import api_router
from app.db.base_class import Base
from app.db.schema_repair import repair_legacy_schema
from app.db.seed import seed_master_data
from app.db.session import SessionLocal, engine

app = FastAPI()

# Repair older developer databases before SQLAlchemy checks for missing tables.
repair_legacy_schema(engine)

# Create tables on startup for the current project setup.
Base.metadata.create_all(bind=engine)

app.include_router(api_router)


@app.on_event("startup")
def startup_seed_master_data():
    # Open a database session for developer-defined master data seeding.
    db = SessionLocal()
    try:
        # Insert or restore predefined categories and product types in an idempotent way.
        seed_master_data(db)
    finally:
        # Always close the session after startup seeding finishes.
        db.close()


@app.get("/")
def root():
    return {"message": "SmartStore AI Running"}
