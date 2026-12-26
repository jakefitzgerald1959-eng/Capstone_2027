import os


class Config:
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    DATABASE_URL = os.environ.get("DATABASE_URL")
    JWT_SECRET = os.environ.get("JWT_SECRET")
    JWT_ALGORITHM = "HS256"
    JWT_EXP_MINUTES = 30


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

    def __init__(self) -> None:
        jwt_secret = os.environ.get("JWT_SECRET") or self.JWT_SECRET
        if not jwt_secret:
            raise ValueError("JWT_SECRET must be set for ProductionConfig")
        self.JWT_SECRET = jwt_secret


config_map = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}
