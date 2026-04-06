from fastapi import APIRouter  # Import APIRouter so all route modules can be combined into one router.

from app.api.routes import bill_items  # Import the bill item route module for registration.
from app.api.routes import bills  # Import the bill route module for registration.
from app.api.routes import categories  # Import the category route module for registration.
from app.api.routes import category_suggestions  # Import the category suggestion route module for registration.
from app.api.routes import compartments  # Import the compartment route module for registration.
from app.api.routes import inventory  # Import the inventory route module for registration.
from app.api.routes import product_suggestions  # Import the product suggestion route module for registration.
from app.api.routes import products  # Import the product route module for registration.
from app.api.routes import purchase_items  # Import the purchase item route module for registration.
from app.api.routes import purchases  # Import the purchase route module for registration.
from app.api.routes import stores  # Import the store route module for registration.
from app.api.routes import vendors  # Import the vendor route module for registration.

api_router = APIRouter()  # Create the top-level router that aggregates every feature router.

api_router.include_router(products.router)  # Register product endpoints on the shared API router.
api_router.include_router(categories.router)  # Register category endpoints on the shared API router.
api_router.include_router(stores.router)  # Register store endpoints on the shared API router.
api_router.include_router(vendors.router)  # Register vendor endpoints on the shared API router.
api_router.include_router(compartments.router)  # Register compartment endpoints on the shared API router.
api_router.include_router(inventory.router)  # Register inventory endpoints on the shared API router.
api_router.include_router(purchases.router)  # Register purchase endpoints on the shared API router.
api_router.include_router(purchase_items.router)  # Register purchase-item endpoints on the shared API router.
api_router.include_router(bills.router)  # Register bill endpoints on the shared API router.
api_router.include_router(bill_items.router)  # Register bill-item endpoints on the shared API router.
api_router.include_router(product_suggestions.router)  # Register product-suggestion endpoints on the shared API router.
api_router.include_router(category_suggestions.router)  # Register category-suggestion endpoints on the shared API router.
