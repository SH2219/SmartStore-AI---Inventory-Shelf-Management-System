from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from app.db.base import Base
from app.db.base_class import SoftDeleteMixin

class Vendor(Base, SoftDeleteMixin):
    """
    Vendor = supplier

    Example:
    - Distributor
    - Wholesaler
    """

    __tablename__ = "vendors"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    contact = Column(String)

    # One vendor -> many purchases
    purchases = relationship("Purchase", back_populates="vendor")
