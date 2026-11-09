from app.db.base_class import Base

# Import all models so SQLAlchemy metadata is populated before create_all().
from app.models.bill import Bill  # noqa: F401
from app.models.bill_item import BillItem  # noqa: F401
from app.models.category import Category  # noqa: F401
from app.models.category_product_type import CategoryProductType  # noqa: F401
from app.models.category_suggestion import CategorySuggestion  # noqa: F401
from app.models.compartment import Compartment  # noqa: F401
from app.models.inventory import Inventory  # noqa: F401
from app.models.knowledge_document import KnowledgeDocument  # noqa: F401
from app.models.product import Product  # noqa: F401
from app.models.product_suggestion import ProductSuggestion  # noqa: F401
from app.models.product_type import ProductType  # noqa: F401
from app.models.purchase import Purchase  # noqa: F401
from app.models.purchase_item import PurchaseItem  # noqa: F401
from app.models.store import Store  # noqa: F401
from app.models.user import User  # noqa: F401
from app.models.user_session import UserSession  # noqa: F401
from app.models.vendor import Vendor  # noqa: F401
