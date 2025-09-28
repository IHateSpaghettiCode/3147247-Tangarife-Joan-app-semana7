# tests/conftest.py
import pytest
import json
from unittest.mock import AsyncMock
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import get_db, Base
from app.models import tipo_b_optimized  # Asegúrate de que Usuario exista
from app.cache.tipo_b_cache import TipoBCache

# ------------------------
# Base de datos de testing en memoria
# ------------------------
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# ------------------------
# Fixture de DB
# ------------------------
@pytest.fixture(scope="function")
def db():
    """Crea y limpia la base de datos en cada test."""
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)

# ------------------------
# Override de get_db para FastAPI
# ------------------------
def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

# ------------------------
# Cliente de testing FastAPI
# ------------------------
@pytest.fixture(scope="function")
def client():
    """Cliente de testing FastAPI."""
    return TestClient(app)

# ------------------------
# Datos de prueba Tipo B
# ------------------------
@pytest.fixture
def tipo_b_data():
    """Datos de muestra genéricos para Tipo B."""
    return {
        "codigo": "B100",
        "categoria": "general",
        "fecha_registro": "2025-01-01T10:00:00",
        "usuario_id": "USR100",
        "prioridad": False,
        "observaciones": "Datos de prueba tipo B"
    }

# ------------------------
# Usuario genérico Tipo B
# ------------------------
@pytest.fixture
def tipo_b_usuario(db):
    """Crea un usuario Tipo B en la base de datos de prueba."""
    usuario = Usuario(
        email="usuario@tipo_b.com",
        rol="tipo_b",
        nombre="Usuario Prueba",
        password="test123"  # Ajusta si tu modelo requiere password hasheado
    )
    db.add(usuario)
    db.commit()
    db.refresh(usuario)
    return usuario

# ------------------------
# Fixture Cache Tipo B
# ------------------------
@pytest.fixture
def tipo_b_cache():
    """Devuelve la clase de cache Tipo B para tests."""
    return TipoBCache

# ------------------------
# Mock Redis para tests
# ------------------------
@pytest.fixture
def mock_redis(monkeypatch):
    """Mock async de Redis para tests de cache."""
    mock = AsyncMock()
    monkeypatch.setattr("app.cache.redis_config.redis_manager.get", mock.get)
    monkeypatch.setattr("app.cache.redis_config.redis_manager.set", mock.set)
    monkeypatch.setattr("app.cache.redis_config.redis_manager.delete", mock.delete)
    monkeypatch.setattr("app.cache.redis_config.redis_manager.clear_pattern", mock.clear_pattern)
    return mock
