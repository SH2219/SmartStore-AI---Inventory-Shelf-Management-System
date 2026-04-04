from sqlalchemy import Column, Boolean

class SoftDeleteMixin:
    """
    Mixin class to add soft delete functionality.

    Instead of deleting records permanently,
    we mark them as deleted.
    """

    # Flag to mark if record is deleted
    is_deleted = Column(Boolean, default=False)