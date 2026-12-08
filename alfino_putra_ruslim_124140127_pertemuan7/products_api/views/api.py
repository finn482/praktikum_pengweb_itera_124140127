"""JSON API views for Category and Product CRUD."""

from marshmallow import ValidationError
from pyramid.httpexceptions import HTTPBadRequest, HTTPNotFound
from pyramid.view import view_config
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from ..schemas.entities import (
    CategorySchema,
    CategoryUpdateSchema,
    ProductSchema,
    ProductUpdateSchema,
)
from ..services.entities import CategoryService, ProductService


def _load_json(request, schema):
    """Parse JSON and validate it with the supplied Marshmallow schema."""
    try:
        payload = request.json_body
        return schema.load(payload)
    except ValueError:
        raise HTTPBadRequest(json_body={"errors": {"body": ["Invalid JSON payload"]}})
    except ValidationError as error:
        raise HTTPBadRequest(json_body={"errors": error.messages})


def _handle_integrity_error(request, message):
    """Roll back the active request transaction and return a JSON 400."""
    request.dbsession.rollback()
    return HTTPBadRequest(json_body={"errors": {"database": [message]}})



@view_config(route_name="home", request_method="GET", renderer="json")
def home(request):
    """Return API status."""
    return {"service": "Products API", "status": "ok"}


@view_config(route_name="categories", request_method="GET", renderer="json")
def get_categories(request):
    """Return all categories with response serialization."""
    rows = CategoryService.get_all(request.dbsession)
    return CategorySchema(many=True).dump(rows)


@view_config(route_name="categories", request_method="POST", renderer="json")
def create_category(request):
    """Validate and create a category."""
    data = _load_json(request, CategorySchema())
    try:
        category = CategoryService.create(request.dbsession, data)
        request.response.status_code = 201
        return CategorySchema().dump(category)
    except IntegrityError:
        return _handle_integrity_error(request, "Nama kategori sudah digunakan")
    except SQLAlchemyError:
        request.dbsession.rollback()
        raise


@view_config(route_name="category", request_method="GET", renderer="json")
def get_category(request):
    """Return one category by ID."""
    category = CategoryService.get_by_id(request.dbsession, int(request.matchdict["id"]))
    if category is None:
        raise HTTPNotFound(json_body={"error": "Kategori tidak ditemukan"})
    return CategorySchema().dump(category)


@view_config(route_name="category", request_method="PUT", renderer="json")
def update_category(request):
    """Validate and update one category."""
    category = CategoryService.get_by_id(request.dbsession, int(request.matchdict["id"]))
    if category is None:
        raise HTTPNotFound(json_body={"error": "Kategori tidak ditemukan"})
    data = _load_json(request, CategoryUpdateSchema())
    if not data:
        raise HTTPBadRequest(json_body={"errors": {"body": ["Tidak ada field untuk diperbarui"]}})
    try:
        return CategorySchema().dump(
            CategoryService.update(request.dbsession, category, data)
        )
    except IntegrityError:
        return _handle_integrity_error(request, "Nama kategori sudah digunakan")
    except SQLAlchemyError:
        request.dbsession.rollback()
        raise


@view_config(route_name="category", request_method="DELETE", renderer="json")
def delete_category(request):
    """Delete a category when it has no related products."""
    category = CategoryService.get_by_id(request.dbsession, int(request.matchdict["id"]))
    if category is None:
        raise HTTPNotFound(json_body={"error": "Kategori tidak ditemukan"})
    if category.products:
        raise HTTPBadRequest(json_body={"errors": {"category": ["Kategori masih memiliki produk"]}})
    CategoryService.delete(request.dbsession, category)
    return {"success": True, "message": "Kategori berhasil dihapus"}


@view_config(route_name="products", request_method="GET", renderer="json")
def get_products(request):
    """Return all products with nested category serialization."""
    rows = ProductService.get_all(request.dbsession)
    return ProductSchema(many=True).dump(rows)


@view_config(route_name="products", request_method="POST", renderer="json")
def create_product(request):
    """Validate and create a product."""
    data = _load_json(request, ProductSchema())
    if CategoryService.get_by_id(request.dbsession, data["category_id"]) is None:
        raise HTTPBadRequest(json_body={"errors": {"category_id": ["Kategori tidak ditemukan"]}})
    if ProductService.get_by_sku(request.dbsession, data["sku"]):
        raise HTTPBadRequest(json_body={"errors": {"sku": ["SKU sudah digunakan"]}})
    try:
        product = ProductService.create(request.dbsession, data)
        request.response.status_code = 201
        return ProductSchema().dump(product)
    except IntegrityError:
        return _handle_integrity_error(request, "SKU sudah digunakan atau kategori tidak valid")
    except SQLAlchemyError:
        request.dbsession.rollback()
        raise


@view_config(route_name="product", request_method="GET", renderer="json")
def get_product(request):
    """Return one product by ID."""
    product = ProductService.get_by_id(request.dbsession, int(request.matchdict["id"]))
    if product is None:
        raise HTTPNotFound(json_body={"error": "Produk tidak ditemukan"})
    return ProductSchema().dump(product)


@view_config(route_name="product", request_method="PUT", renderer="json")
def update_product(request):
    """Validate and update one product."""
    product = ProductService.get_by_id(request.dbsession, int(request.matchdict["id"]))
    if product is None:
        raise HTTPNotFound(json_body={"error": "Produk tidak ditemukan"})
    data = _load_json(request, ProductUpdateSchema())
    if not data:
        raise HTTPBadRequest(json_body={"errors": {"body": ["Tidak ada field untuk diperbarui"]}})
    if "category_id" in data and CategoryService.get_by_id(request.dbsession, data["category_id"]) is None:
        raise HTTPBadRequest(json_body={"errors": {"category_id": ["Kategori tidak ditemukan"]}})
    if "sku" in request.json_body:
        raise HTTPBadRequest(json_body={"errors": {"sku": ["SKU tidak dapat diubah"]}})
    try:
        return ProductSchema().dump(ProductService.update(request.dbsession, product, data))
    except IntegrityError:
        return _handle_integrity_error(request, "Data produk tidak valid")
    except SQLAlchemyError:
        request.dbsession.rollback()
        raise


@view_config(route_name="product", request_method="DELETE", renderer="json")
def delete_product(request):
    """Delete a product by ID."""
    product = ProductService.get_by_id(request.dbsession, int(request.matchdict["id"]))
    if product is None:
        raise HTTPNotFound(json_body={"error": "Produk tidak ditemukan"})
    ProductService.delete(request.dbsession, product)
    return {"success": True, "message": "Produk berhasil dihapus"}
