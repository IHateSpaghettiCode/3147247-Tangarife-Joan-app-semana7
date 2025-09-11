# tests/test_lab.py
import pytest
from fastapi import status
from app.main import db_muestras, current_id

@pytest.fixture(autouse=True)
def limpiar_db():
    global current_id
    db_muestras.clear()
    current_id = 1
    
class TestLaboratorio:
    """Tests para dominio Laboratorio - entidad muestra"""

    def test_lab_create_muestra_success(self, client, lab_muestra_data):
        response = client.post("/muestras/", json=lab_muestra_data)
        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["codigo_muestra"] == lab_muestra_data["codigo_muestra"]
        assert "id" in data

    def test_lab_create_muestra_codigo_vacio(self, client, lab_muestra_data):
        data = lab_muestra_data.copy()
        data["codigo_muestra"] = ""
        response = client.post("/muestras/", json=data)
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    def test_lab_create_muestra_codigo_unico(self, client, lab_muestra_data):
        data = lab_muestra_data.copy()
        data["codigo_muestra"] = "LAB200"
        response1 = client.post("/muestras/", json=data)
        assert response1.status_code == status.HTTP_201_CREATED

        response2 = client.post("/muestras/", json=data)
        assert response2.status_code == status.HTTP_400_BAD_REQUEST
        assert "codigo_muestra" in response2.json().get("detail", "")

    def test_lab_get_muestra_by_id_success(self, client, lab_muestra_data):
        create_resp = client.post("/muestras/", json=lab_muestra_data)
        print("Resp creación muestra:", create_resp.json())
        created_id = create_resp.json()["id"]

        response = client.get(f"/muestras/{created_id}")
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["id"] == created_id
        assert data["codigo_muestra"] == lab_muestra_data["codigo_muestra"]

    def test_lab_get_muestra_not_found(self, client):
        response = client.get("/muestras/99999")
        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_lab_urgente_requiere_observaciones(self, client, lab_muestra_data):
        data = lab_muestra_data.copy()
        data["codigo_muestra"] = "LAB300"
        data["urgente"] = True
        data["observaciones"] = ""
        response = client.post("/muestras/", json=data)
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    def test_lab_listar_muestras(self, client):
        for i in range(3):
            data = {
                "codigo_muestra": f"LAB40{i}",
                "tipo_analisis": "perfil_lipidico",
                "fecha_toma": f"2024-12-2{i}T09:00:00",
                "paciente_id": f"PAC40{i}",
                "urgente": False,
                "observaciones": ""
            }
            client.post("/muestras/", json=data)

        response = client.get("/muestras/")
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 3
