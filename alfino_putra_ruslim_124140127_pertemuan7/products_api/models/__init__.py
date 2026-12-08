"""Database configuration and request-scoped SQLAlchemy session."""

import os

import zope.sqlalchemy
from dotenv import load_dotenv
from sqlalchemy import engine_from_config
from sqlalchemy.engine import URL
from sqlalchemy.orm import configure_mappers, sessionmaker

from .entities import Category, Product  # noqa: F401
from .meta import Base

configure_mappers()


def get_database_url():
    """Build the PostgreSQL URL using values from the local .env file."""
    load_dotenv()
    return URL.create(
        drivername="postgresql+psycopg2",
        username=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD", "postgres"),
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "5432")),
        database=os.getenv("DB_NAME", "products_api_db"),
    ).render_as_string(hide_password=False)


def get_engine(settings, prefix="sqlalchemy."):
    """Create SQLAlchemy engine from Pyramid settings."""
    settings = dict(settings)
    if not settings.get(f"{prefix}url"):
        settings[f"{prefix}url"] = get_database_url()
    return engine_from_config(settings, prefix)


def includeme(config):
    """Register SQLAlchemy and request.dbsession with Pyramid."""
    settings = config.get_settings()
    settings["tm.manager_hook"] = "pyramid_tm.explicit_manager"
    engine = settings.get("dbengine") or get_engine(settings)
    factory = sessionmaker(bind=engine)
    config.registry["dbsession_factory"] = factory
    config.registry["dbengine"] = engine

    def dbsession(request):
        session = factory()
        zope.sqlalchemy.register(session, transaction_manager=request.tm)
        return session

    config.add_request_method(dbsession, "dbsession", reify=True)


__all__ = ["Base", "Category", "Product", "get_database_url"]
