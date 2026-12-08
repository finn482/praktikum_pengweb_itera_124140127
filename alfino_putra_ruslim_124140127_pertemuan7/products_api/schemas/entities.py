"""Marshmallow schemas for categories and products."""

from marshmallow import Schema, fields, validate


class CategorySchema(Schema):
    """Serialize category data and validate category input."""

    id = fields.Integer(dump_only=True)
    name = fields.String(required=True, validate=validate.Length(min=2, max=80))
    description = fields.String(allow_none=True, validate=validate.Length(max=500))
    created_at = fields.DateTime(dump_only=True)


class CategoryUpdateSchema(Schema):
    """Validate partial category updates."""

    name = fields.String(validate=validate.Length(min=2, max=80))
    description = fields.String(allow_none=True, validate=validate.Length(max=500))


class ProductSchema(Schema):
    """Serialize product data and validate product input."""

    id = fields.Integer(dump_only=True)
    name = fields.String(required=True, validate=validate.Length(min=2, max=100))
    description = fields.String(allow_none=True, validate=validate.Length(max=500))
    price = fields.Float(required=True, validate=validate.Range(min=0.01))
    sku = fields.String(required=True, validate=validate.Length(min=3, max=50))
    is_active = fields.Boolean(load_default=True)
    category_id = fields.Integer(required=True, validate=validate.Range(min=1))
    category = fields.Nested(CategorySchema, dump_only=True)
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)


class ProductUpdateSchema(Schema):
    """Validate partial product updates."""

    name = fields.String(validate=validate.Length(min=2, max=100))
    description = fields.String(allow_none=True, validate=validate.Length(max=500))
    price = fields.Float(validate=validate.Range(min=0.01))
    is_active = fields.Boolean()
    category_id = fields.Integer(validate=validate.Range(min=1))
