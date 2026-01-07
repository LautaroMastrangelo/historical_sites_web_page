from os import environ
from datetime import timedelta


class Config:
    FLASK_SESSION_TYPE = "filesystem"

    TESTING = False
    SECRET_KEY = "secrect_key"
    SESSION_TYPE = "filesystem"
    CORS_ORIGINS = [
        "http://localhost:5173",
    ]
    CORS_RESOURCES = [r"/api/*"]
    SQLALCHEMY_ENGINES_OPTIONS = {
        "pool_size": 10,
        "pool_recycled": 60,
        "pool_pre_ping": True,
    }
    GOOGLE_CLIENT_ID = environ.get("GOOGLE_CLIENT_ID")

    SESSION_COOKIE_SECURE = False
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    PERMANENT_SESSION_LIFETIME = timedelta(hours=1)
    SESSION_COOKIE_NAME = "admin_session"

    JWT_TOKEN_LOCATION = ["headers", "cookies"]
    JWT_ALGORITHM = "HS256"
    JWT_COOKIE_SECURE = False
    JWT_COOKIE_CSRF_PROTECT = False
    JWT_ACCESS_COOKIE_PATH = "/"
    JWT_COOKIE_SAMESITE = "Lax"


class ProductionConfig(Config):
    ENV = "production"
    DEBUG = False
    DB_HOST = environ.get("DATABASE_HOST")
    DB_NAME = environ.get("DATABASE_NAME")
    DB_PASSWORD = environ.get("DATABASE_PASSWORD")
    DB_PORT = environ.get("DATABASE_PORT")
    DB_USERNAME = environ.get("DATABASE_USERNAME")
    DB_SCHEME = "postgresql"

    MINIO_ENDPOINT = environ.get("MINIO_SERVER")
    MINIO_ACCESS_KEY = environ.get("MINIO_ACCESS_KEY")
    MINIO_SECRET_KEY = environ.get("MINIO_SECRET_KEY")
    MINIO_SECURE = True
    MINIO_BUCKET = "grupo38"

    SQLALCHEMY_ENGINES = {
        "default": f"{DB_SCHEME}://{DB_USERNAME}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    }

    CORS_ORIGINS = ["https://grupo38.proyecto2025.linti.unlp.edu.ar"]
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Strict"
    PERMANENT_SESSION_LIFETIME = timedelta(minutes=30)

    JWT_COOKIE_SECURE = True
    JWT_COOKIE_CSRF_PROTECT = True
    JWT_COOKIE_SAMESITE = "Strict"


class DevelopmentConfig(Config):
    SECRET_KEY = "your_development_secret_key"
    GOOGLE_CLIENT_ID = environ.get(
        "GOOGLE_CLIENT_ID",
        "658643363520-u9ecsctba4inp8blb5qai4mafo4ikk3r.apps.googleusercontent.com",
    )

    MINIO_ENDPOINT = "minio.proyecto2025.linti.unlp.edu.ar:443"
    MINIO_ACCESS_KEY = "BWJlRGBRpbiaG1migGl5"
    MINIO_SECRET_KEY = "yGEx6JLZw2XYoECjV09yfvlcDlz7nsZuWUCLE83g"
    MINIO_SECURE = True
    MINIO_PUBLIC_URL = "https://minio.proyecto2025.linti.unlp.edu.ar"
    MINIO_BUCKET = "grupo38"

    DB_USER = environ.get("DB_USER") or "postgres"
    DB_PASSWORD = environ.get("DB_PASSWORD") or "admin"
    DB_HOST = environ.get("DB_HOST") or "db"
    DB_PORT = environ.get("DB_PORT") or "5432"
    DB_NAME = environ.get("DB_NAME") or "postgres"
    DB_SCHEME = "postgresql+psycopg2"

    SQLALCHEMY_ENGINES = {
        "default": f"{DB_SCHEME}://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    }


class TestingConfig(Config):
    ENV = "testing"
    TESTING = True
    DEBUG = True


config = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "testing": TestingConfig,
}
