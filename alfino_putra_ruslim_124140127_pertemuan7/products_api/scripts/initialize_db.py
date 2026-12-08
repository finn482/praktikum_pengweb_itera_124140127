"""Idempotent sample data seeding for categories and products."""

from pyramid.paster import bootstrap, setup_logging
from sqlalchemy import select

from ..models.entities import Category, Product


SEED_CATEGORIES = [
    {"name": "Elektronik", "description": "Perangkat elektronik dan aksesorinya"},
    {"name": "Buku", "description": "Buku bacaan dan referensi"},
]


def seed(session):
    """Insert sample categories and products only when absent."""
    categories = {}
    for data in SEED_CATEGORIES:
        category = session.scalar(select(Category).where(Category.name == data["name"]))
        if category is None:
            category = Category(**data)
            session.add(category)
            session.flush()
        categories[data["name"]] = category

    samples = [
        {"name": "Keyboard Mekanik", "description": "Keyboard untuk penggunaan harian", "price": 450000, "sku": "ELK-001", "category_id": categories["Elektronik"].id},
        {"name": "Dasar Pemrograman Python", "description": "Buku pengantar Python", "price": 95000, "sku": "BUK-001", "category_id": categories["Buku"].id},
    ]
    for data in samples:
        if session.scalar(select(Product).where(Product.sku == data["sku"])) is None:
            session.add(Product(**data))


def main(argv=None):
    """Seed the database using Pyramid's transaction manager."""
    config_uri = "development.ini"
    setup_logging(config_uri)
    env = bootstrap(config_uri)
    try:
        with env["request"].tm:
            seed(env["request"].dbsession)
        print("Seeding kategori dan produk selesai.")
    finally:
        env["closer"]()


if __name__ == "__main__":
    main()
