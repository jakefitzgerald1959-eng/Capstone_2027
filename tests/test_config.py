import pytest
from capstone_app.config import ProductionConfig


def test_production_config_requires_jwt_secret(monkeypatch):
    monkeypatch.delenv("JWT_SECRET", raising=False)
    monkeypatch.setenv("DATABASE_URL", "postgresql://user:pass@localhost:5432/capstone")

    with pytest.raises(ValueError, match="JWT_SECRET"):
        ProductionConfig()
