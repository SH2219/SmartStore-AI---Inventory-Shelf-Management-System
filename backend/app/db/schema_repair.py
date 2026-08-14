from sqlalchemy import inspect, text
from sqlalchemy.engine import Engine


def repair_legacy_schema(engine: Engine) -> None:
    """
    Apply small compatibility fixes for local developer databases.

    This keeps the current code working when the database was created from an
    older model version and has not yet been migrated with Alembic.
    """

    inspector = inspect(engine)

    if "products" not in inspector.get_table_names():
        return

    product_columns = {column["name"] for column in inspector.get_columns("products")}

    with engine.begin() as connection:
        if "product_type_id" not in product_columns:
            # Add the new foreign-key column expected by the current Product model.
            connection.execute(
                text("ALTER TABLE products ADD COLUMN product_type_id INTEGER")
            )

            # Add a foreign-key constraint only after the column exists.
            connection.execute(text("""
                    ALTER TABLE products
                    ADD CONSTRAINT fk_products_product_type_id
                    FOREIGN KEY (product_type_id)
                    REFERENCES product_types (id)
                    ON DELETE CASCADE
                    """))

            # Create an index so joins/filtering on product_type_id stay fast.
            connection.execute(text("""
                    CREATE INDEX IF NOT EXISTS ix_products_product_type_id
                    ON products (product_type_id)
                    """))

        if "category_id" in product_columns:
            # Older schemas required category_id, but the current Product model no longer writes it.
            connection.execute(
                text("ALTER TABLE products ALTER COLUMN category_id DROP NOT NULL")
            )
