from fastapi import FastAPI
from app.db.base import Base
from app.db.session import engine

# Import models (VERY IMPORTANT)
# The line `from models import store, product, category, compartment, inventory` is importing specific
# models or classes from a module named `models`. These models likely represent entities in the
# database schema such as a store, product, category, compartment, and inventory. By importing these
# models, the FastAPI application gains access to their definitions and can interact with the
# corresponding database tables or collections. This allows the application to perform operations like
# querying, inserting, updating, and deleting data related to these entities.
# from models import store, product, category, compartment, inventory

app = FastAPI()

# Create tables
Base.metadata.create_all(bind=engine)

@app.get("/")
def root():
    return {"message": "SmartStore AI Running 🚀"}