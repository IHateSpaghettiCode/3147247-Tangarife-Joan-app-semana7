# tests/test_tipo_b_auth.py
import pytest
from fastapi import status

class TestTipoBAuth:
    """Tests de autenticación para dominio Tipo B"""

    def test_tipo_b_registro_usuario(self, client):
        usuario = {
            "email": "usuario@tipo_b.com",
            "password": "Password123!",
            "rol": "usuario"
        }
        response = client.post("/registro-usuario/", json=usuario)
        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["msg"] == "Usuario creado"

    def test_tipo_b_login_usuario(self, client):
        login_data = {
            "username": "usuario@tipo_b.com",
            "password": "Password123!"
        }
        response = client.post("/token", data=login_data)
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"

    def test_tipo_b_acceso_endpoint_protegido(self, client):
        login_data = {
            "username": "usuario@tipo_b.com",
            "password": "Password123!"
        }
        login_resp = client.post("/token", data=login_data)
        token = login_resp.json().get("access_token")
        headers = {"Authorization": f"Bearer {token}"}

        response = client.get("/endpoint-protegido", headers=headers)
        assert response.status_code == status.HTTP_200_OK
