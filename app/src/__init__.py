import logging
import sys

from flask import Flask

from .config import load_config


def create_app(overrides=None):
    app = Flask(__name__)
    app.config.update(load_config())
    app.config.update(overrides or {})

    if not app.config["SQLALCHEMY_DATABASE_URI"]:
        raise RuntimeError("Brak zmiennej środowiskowej DATABASE_URL")

    configure_logging(app.config["APP_ENV"])
    return app


def configure_logging(app_env):
    logging.basicConfig(
        stream=sys.stdout,
        level=logging.DEBUG if app_env == "development" else logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
