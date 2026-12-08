import os

from pyramid.config import Configurator

from .models import get_database_url


def main(global_config, **settings):
    """Create the Products API WSGI application."""
    testing = "dbengine" in settings or "testing" in str(
        (global_config or {}).get("__file__", "")
    ).lower()
    if not testing:
        settings["sqlalchemy.url"] = os.getenv("DATABASE_URL") or get_database_url()

    with Configurator(settings=settings) as config:
        config.include("pyramid_tm")
        config.include(".models")
        config.include(".routes")
        config.scan(".views")
        return config.make_wsgi_app()
