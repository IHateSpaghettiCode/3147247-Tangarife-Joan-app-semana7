# tests/test_tipo_b.py
import pytest
from fastapi import status
from app.main import db_items, current_id, app

@pytest.fixture(autouse=True)
def limpiar_db():
    """Limpia la 'base de datos' en memoria antes de cada test."""
    global current_id
    db_items.clear()
    current_id = 1

@pytest.fixture
def tipo_b_item_data():
    """Datos de ejemplo para un item Tipo B."""
    return {
        "codigo_item": "B100",
        "tipo_analisis": "general",
        "fecha_toma": "2025-01-01T10:00:00",
        "paciente_id": "PAC100",
        "urgente": False,
        "observaciones": "Datos de prueba tipo B"
    }

class TestTipoB:
    """Tests para dominio Tipo B - entidad item"""

    def test_tipo_b_create_item_success(self, tipo_b_item_data):
        from fastapi.testclient import TestClient
        client = TestClient(app)

        response = client.post("/items/", json=tipo_b_item_data)
        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["codigo_item"] == tipo_b_item_data["codigo_item"]
        assert "id" in data

    def test_tipo_b_create_item_codigo_vacio(self, tipo_b_item_data):
        from fastapi.testclient import TestClient
        client = TestClient(app)

        data = tipo_b_item_data.copy()
        data["codigo_item"] = ""
        response = client.post("/items/", json=data)
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    def test_tipo_b_create_item_codigo_unico(self, tipo_b_item_data):
        from fastapi.testclient import TestClient
        client = TestClient(app)

        data = tipo_b_item_data.copy()
        data["codigo_item"] = "B200"

        response1 = client.post("/items/", json=data)
        assert response1.status_code == status.HTTP_201_CREATED

        response2 = client.post("/items/", json=data)
        assert response2.status_code == status.HTTP_400_BAD_REQUEST
        assert "codigo_item" in response2.json().get("detail", "")

    def test_tipo_b_get_item_by_id_success(self, tipo_b_item_data):
        from fastapi.testclient import TestClient
        client = TestClient(app)

        create_resp = client.post("/items/", json=tipo_b_item_data)
        created_id = create_resp.json()["id"]

        response = client.get(f"/items/{created_id}")
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["id"] == created_id
        assert data["codigo_item"] == tipo_b_item_data["codigo_item"]

    def test_tipo_b_get_item_not_found(self):
        from fastapi.testclient import TestClient
        client = TestClient(app)

        response = client.get("/items/99999")
        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_tipo_b_urgente_requiere_observaciones(self, tipo_b_item_data):
        from fastapi.testclient import TestClient
        client = TestClient(app)

        data = tipo_b_item_data.copy()
        data["codigo_item"] = "B300"
        data["urgente"] = True
        data["observaciones"] = ""

        response = client.post("/items/", json=data)
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    def test_tipo_b_listar_items(self):
        from fastapi.testclient import TestClient
        client = TestClient(app)

        for i in range(3):
            data = {
                "codigo_item": f"B40{i}",
                "tipo_analisis": "generico",
                "fecha_toma": f"2024-12-2{i}T09:00:00",
                "paciente_id": f"PAC40{i}",
                "urgente": False,
                "observaciones": ""
            }
            client.post("/items/", json=data)

        response = client.get("/items/")
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 3
