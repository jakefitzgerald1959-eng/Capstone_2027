import os


class Config:
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    DATABASE_URL = os.environ.get("DATABASE_URL")
    JWT_SECRET = os.environ.get("JWT_SECRET")


class DevelopmentConfig(Config):
    ENV_NAME = "development"
    SQLALCHEMY_DATABASE_URI = Config.DATABASE_URL or "sqlite:///dev.db"
    JWT_SECRET = Config.JWT_SECRET or "dev-jwt-secret-change-me"


class TestingConfig(Config):
    ENV_NAME = "testing"
    TESTING = True
    SQLALCHEMY_DATABASE_URI = Config.DATABASE_URL or "sqlite:///test.db"
    JWT_SECRET = Config.JWT_SECRET or "test-jwt-secret"


class ProductionConfig(Config):
    ENV_NAME = "production"
    SQLALCHEMY_DATABASE_URI = Config.DATABASE_URL


config_map = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}
