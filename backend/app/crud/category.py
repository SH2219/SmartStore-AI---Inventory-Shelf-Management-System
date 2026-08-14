from sqlalchemy.orm import Session  # import Session type for database operations

from app.models.category import Category  # import Category ORM model
from app.schemas.category import (
    CategoryCreate,  # import CategoryCreate schema for category payloads
)


# CREATE CATEGORY
def create_category(db: Session, category: CategoryCreate):
    db_category = Category(
        name=category.name
    )  # create Category instance from schema data
    db.add(db_category)  # add new category to session
    db.flush()  # flush so the new category gets an ID inside the current transaction
    return db_category  # return newly created category


# GET ALL CATEGORIES (exclude deleted)
def get_categories(db: Session):
    return (
        db.query(Category).filter(Category.is_deleted.is_(False)).all()
    )  # return active categories only


# GET CATEGORY BY ID
def get_category_by_id(db: Session, category_id: int):
    return (
        db.query(Category)
        .filter(
            Category.id == category_id,  # filter by matching ID
            Category.is_deleted.is_(False),  # exclude deleted categories
        )
        .first()
    )  # return first matched category or None


# UPDATE CATEGORY
def update_category(db: Session, category_id: int, updated_data: CategoryCreate):
    db_category = get_category_by_id(db, category_id)  # fetch existing category

    if not db_category:
        return None  # return None if category does not exist

    db_category.name = updated_data.name  # update category name
    return db_category  # return updated category


# SOFT DELETE CATEGORY
def delete_category(db: Session, category_id: int):
    db_category = get_category_by_id(db, category_id)  # fetch category for deletion

    if not db_category:
        return None  # return None if category not found

    db_category.is_deleted = True  # mark category as deleted without removing it
    return db_category  # return soft deleted category
