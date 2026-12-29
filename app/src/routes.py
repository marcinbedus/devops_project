from flask import Blueprint, current_app, jsonify
from sqlalchemy import text

from .models import db

bp = Blueprint("main", __name__)


@bp.get("/health")
def health():
    try:
        db.session.execute(text("SELECT 1"))
    except Exception:
        current_app.logger.exception("Baza danych nie odpowiada")
        return jsonify(status="error", db="error"), 503
    return jsonify(status="ok", db="ok")
