from decimal import Decimal

from flask import Blueprint, current_app, jsonify, request
from sqlalchemy import text

from .models import Product, db
from .validation import validate_product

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


@bp.post("/api/products")
def create_product():
    data = request.get_json(silent=True)
    error = validate_product(data)
    if error:
        return jsonify(error=error), 400

    product = Product(name=data["name"].strip(), price=Decimal(str(data["price"])))
    db.session.add(product)
    db.session.commit()
    current_app.logger.info("Dodano produkt id=%s", product.id)
    return jsonify(product.to_dict()), 201


@bp.get(f"/api/products/<int(max={MAX_ID}):product_id>")
def get_product(product_id):
    product = db.session.get(Product, product_id)
    if product is None:
        return jsonify(error="Nie ma produktu o takim id"), 404
    return jsonify(product.to_dict())
