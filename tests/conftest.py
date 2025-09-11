# tests/conftest.py
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import get_db, Base

# Base de datos de testing específica para laboratorio
SQLALCHEMY_DATABASE_URL = "sqlite:///./test_lab.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture(scope="function")
def db():
    """Fixture para crear y limpiar la base de datos en cada test."""
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)

def override_get_db():
    """Override para usar la base de datos de testing en FastAPI."""
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

@pytest.fixture(scope="module")
def client():
    """Cliente de testing FastAPI."""
    return TestClient(app)

@pytest.fixture
def lab_muestra_data():
    """Datos de muestra válidos para laboratorio."""
    return {
        "codigo_muestra": "LAB100",
        "tipo_analisis": "hemograma_completo",
        "fecha_toma": "2024-12-20T08:00:00",
        "paciente_id": "PAC100",
        "urgente": False,
        "observaciones": "Paciente en ayunas 12 horas"
    }

@pytest.fixture
def lab_usuario_tecnico(db):
    """Fixture para crear usuario técnico laboratorio."""
    # Aquí deberías crear el usuario en la base de datos, ejemplo:
    # usuario = Usuario(email="tecnico@lab.com", rol="tecnico", ...)
    # db.add(usuario)
    # db.commit()
    # return usuario
    pass  # Implementa según tu modelo de usuario
