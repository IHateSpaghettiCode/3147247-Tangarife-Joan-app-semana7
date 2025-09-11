# tests/test_lab_auth.py
import pytest
from fastapi import status

class TestLabAuth:
    """Tests de autenticación para dominio Laboratorio"""

    def test_lab_registro_tecnico(self, client):
        usuario = {
            "email": "tecnico@lab.com",
            "password": "Password123!",
            "rol": "tecnico"
        }
        response = client.post("/registro-tecnico/", json=usuario)
        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["msg"] == "Usuario creado"

    def test_lab_login_tecnico(self, client):
        login_data = {
            "username": "tecnico@lab.com",
            "password": "Password123!"
        }
        response = client.post("/token", data=login_data)
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"

    def test_lab_acceso_endpoint_protegido(self, client):
        login_data = {
            "username": "tecnico@lab.com",
            "password": "Password123!"
        }
        login_resp = client.post("/token", data=login_data)
        token = login_resp.json().get("access_token")
        headers = {"Authorization": f"Bearer {token}"}

        response = client.get("/endpoint-protegido", headers=headers)
        assert response.status_code == status.HTTP_200_OK
