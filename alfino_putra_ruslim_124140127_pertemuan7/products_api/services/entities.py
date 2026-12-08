"""Business operations for categories and products."""

from sqlalchemy import select

from ..models.entities import Category, Product


class CategoryService:
    """Database operations for Category."""

    @staticmethod
    def get_all(session):
        """Return all categories in stable ID order."""
        return session.scalars(select(Category).order_by(Category.id)).all()

    @staticmethod
    def get_by_id(session, category_id):
        """Return category by primary key, or None."""
        return session.get(Category, category_id)

    @staticmethod
    def create(session, data):
        """Create and flush one category."""
        category = Category(**data)
        session.add(category)
        session.flush()
        return category

    @staticmethod
    def update(session, category, data):
        """Apply validated fields to a category."""
        for field, value in data.items():
            setattr(category, field, value)
        session.flush()
        return category

    @staticmethod
    def delete(session, category):
        """Delete a category and flush the change."""
        session.delete(category)
        session.flush()


class ProductService:
    """Database operations and business rules for Product."""

    @staticmethod
    def get_all(session):
        """Return products with categories eagerly loaded."""
        return session.scalars(
            select(Product).order_by(Product.id)
        ).all()

    @staticmethod
    def get_by_id(session, product_id):
        """Return product by primary key, or None."""
        return session.get(Product, product_id)

    @staticmethod
    def get_by_sku(session, sku):
        """Return product matching SKU, or None."""
        return session.scalar(select(Product).where(Product.sku == sku))

    @staticmethod
    def create(session, data):
        """Create and flush one product."""
        product = Product(**data)
        session.add(product)
        session.flush()
        return product

    @staticmethod
    def update(session, product, data):
        """Apply validated fields to a product."""
        for field, value in data.items():
            setattr(product, field, value)
        session.flush()
        return product

    @staticmethod
    def delete(session, product):
        """Permanently delete a product."""
        session.delete(product)
        session.flush()
