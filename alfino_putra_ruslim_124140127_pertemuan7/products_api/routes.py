"""URL dispatch configuration."""


def includeme(config):
    """Register category and product API routes."""
    config.add_route("home", "/")
    config.add_route("categories", "/api/v1/categories")
    config.add_route("category", "/api/v1/categories/{id}")
    config.add_route("products", "/api/v1/products")
    config.add_route("product", "/api/v1/products/{id}")
