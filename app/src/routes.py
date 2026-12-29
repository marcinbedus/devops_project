from flask import Blueprint, current_app, jsonify
from sqlalchemy import text

from .models import Product, db

bp = Blueprint("main", __name__)

MAX_ID = 2_147_483_647


@bp.get("/health")
def health():
    try:
        db.session.execute(text("SELECT 1"))
    except Exception:
        current_app.logger.exception("Baza danych nie odpowiada")
        return jsonify(status="error", db="error"), 503
    return jsonify(status="ok", db="ok")


@bp.get("/api/products")
def list_products():
    products = db.session.execute(db.select(Product).order_by(Product.id)).scalars()
    return jsonify([product.to_dict() for product in products])


@bp.get(f"/api/products/<int(max={MAX_ID}):product_id>")
def get_product(product_id):
    product = db.session.get(Product, product_id)
    if product is None:
        return jsonify(error="Nie ma produktu o takim id"), 404
    return jsonify(product.to_dict())
