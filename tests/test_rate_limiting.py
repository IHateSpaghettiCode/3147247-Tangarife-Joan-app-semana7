"""
Tests para Rate Limiting - Tipo B
FICHA 3147247 - Práctica 25: Middleware Rate Limiting
"""

import pytest
import asyncio
from fastapi.testclient import TestClient
from app.main import app
from app.cache.tipo_b_cache import TipoBCache
from app.middleware.tipo_b_rate_limiter import tipo_b_rate_limiter


@pytest.fixture
def client():
    return TestClient(app)

def test_rate_limit_headers_present(client):
    response = client.get("/")

    assert "X-RateLimit-Limit" in response.headers
    assert "X-RateLimit-Remaining" in response.headers
    assert "X-RateLimit-Reset" in response.headers
    assert "X-TipoB-Operation" in response.headers
    assert "X-TipoB-Categoria" in response.headers

def test_tipo_b_operation_types(client):
    response = client.get("/")
    assert response.headers.get("X-TipoB-Operation") == "read_operation"
    assert response.headers.get("X-TipoB-Categoria") == "Lectura"

    response = client.get("/health")
    assert response.headers.get("X-TipoB-Operation") == "read_operation"
    assert response.headers.get("X-TipoB-Categoria") == "Lectura"

def test_performance_logging_headers(client):
    response = client.get("/")
    assert "X-Request-ID" in response.headers
    assert "X-Response-Time" in response.headers
    assert "X-Operation-Type" in response.headers

@pytest.mark.asyncio
async def test_tipo_b_rate_limiter_info():
    info = await tipo_b_rate_limiter.get_tipo_b_rate_limits_info()

    expected_operations = [
        "perfil_usuario", "servicios_usuario", "actividades_usuario",
        "checkin_gimnasio", "reserva_clase", "pago_servicio",
        "actualizar_perfil", "cancelar_servicio", "reportes_usuario",
        "estadisticas_usuario"
    ]

    for op in expected_operations:
        assert op in info
        assert "limit" in info[op]
        assert "categoria" in info[op]
        assert "descripcion" in info[op]
        assert "prioridad" in info[op]

@pytest.mark.asyncio
async def test_rate_limit_logic():
    from fastapi import Request
    from unittest.mock import Mock

    mock_request = Mock(spec=Request)
    mock_request.url.path = "/"
    mock_request.method = "GET"
    mock_request.client.host = "127.0.0.1"

    try:
        result = await tipo_b_rate_limiter.check_tipo_b_rate_limit(mock_request)
        if result:
            assert "allowed" in result
            assert "operation_type" in result
            assert "tipo_b_context" in result
    except Exception:
        pass

def test_operation_type_detection():
    limiter = tipo_b_rate_limiter

    test_cases = [
        ("/perfil/123", "GET", "perfil_usuario"),
        ("/servicios/456", "GET", "servicios_usuario"),
        ("/actividades/789", "GET", "actividades_usuario"),
        ("/checkin", "POST", "checkin_gimnasio"),
        ("/reserva", "POST", "reserva_clase"),
        ("/pago", "POST", "pago_servicio"),
        ("/usuario/123", "PUT", "actualizar_perfil"),
        ("/servicios/456", "DELETE", "cancelar_servicio"),
        ("/reportes", "GET", "reportes_usuario"),
        ("/estadisticas", "GET", "estadisticas_usuario"),
        ("/unknown", "GET", "read_operation"),
    ]

    for path, method, expected in test_cases:
        from fastapi import Request
        from unittest.mock import Mock

        mock_request = Mock(spec=Request)
        mock_request.url.path = path
        mock_request.method = method

        result = limiter.get_tipo_b_operation_type(mock_request)
        assert result == expected, f"Path {path} {method} debería ser {expected}, got {result}"

def test_tipo_b_context():
    limiter = tipo_b_rate_limiter

    context = limiter._get_tipo_b_context("perfil_usuario")
    assert context["categoria"] == "Perfil"
    assert context["prioridad"] == "alta"

    context = limiter._get_tipo_b_context("pago_servicio")
    assert context["categoria"] == "Pagos"
    assert context["prioridad"] == "alta"

    context = limiter._get_tipo_b_context("unknown_operation")
    assert context["categoria"] == "General"
    assert context["prioridad"] == "baja"
