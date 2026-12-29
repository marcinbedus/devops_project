import os


def load_config():
    return {
        "SQLALCHEMY_DATABASE_URI": os.environ.get("DATABASE_URL"),
        "APP_ENV": os.environ.get("APP_ENV", "production"),
    }
