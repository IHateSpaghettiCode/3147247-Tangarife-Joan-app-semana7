"""
Rate Limiter Específico para Tipo B - Servicios de Usuario
FICHA 3147247 - Práctica 25: Middleware Rate Limiting
"""

from fastapi import Request
from typing import Dict
from app.middleware.rate_limiter import universal_rate_limiter

class TipoBRateLimiter:
    """Rate limiter específico para operaciones de usuario Tipo B"""

    def __init__(self):
        # Límites específicos para Tipo B
        self.tipo_b_limits = {
            "perfil_usuario": "40/minute",
            "servicios_usuario": "25/minute",
            "actividades_usuario": "15/minute",
            "checkin_b": "10/minute",
            "reserva_clase": "5/minute",
            "pago_servicio": "2/minute",
            "actualizar_perfil": "10/minute",
            "cancelar_servicio": "5/minute",
            "reportes_usuario": "10/minute",
            "estadisticas_usuario": "20/minute"
        }
        # Registrar límites en el rate limiter universal
        universal_rate_limiter.rate_limits.update(self.tipo_b_limits)

    def get_tipo_b_operation_type(self, request: Request) -> str:
        """Determinar tipo de operación específico para Tipo B"""
        path = request.url.path
        method = request.method

        if "/perfil" in path or "/profile" in path:
            return "perfil_usuario"
        elif "/servicios" in path or "/services" in path:
            if method == "GET":
                return "servicios_usuario"
            elif method in ["POST", "PUT"]:
                return "reserva_clase"
            elif method == "DELETE":
                return "cancelar_servicio"
        elif "/actividades" in path or "/activities" in path:
            return "actividades_usuario"
        elif "/checkin" in path or "/check-in" in path:
            return "checkin_b"
        elif "/pago" in path or "/payment" in path:
            return "pago_servicio"
        elif method in ["PUT", "PATCH"] and ("/usuario" in path or "/user" in path):
            return "actualizar_perfil"
        elif "/reportes" in path or "/reports" in path:
            return "reportes_usuario"
        elif "/estadisticas" in path or "/stats" in path:
            return "estadisticas_usuario"

        return "read_operations"

    async def check_tipo_b_rate_limit(self, request: Request) -> Dict[str, any]:
        """Verificar rate limit específico para Tipo B"""
        operation_type = self.get_tipo_b_operation_type(request)
        identifier = universal_rate_limiter.get_identifier(request)

        rate_limit_info = await universal_rate_limiter.check_rate_limit(
            identifier, operation_type
        )

        rate_limit_info["operation_type"] = operation_type
        rate_limit_info["tipo_b_context"] = self._get_tipo_b_context(operation_type)
        return rate_limit_info

    def _get_tipo_b_context(self, operation_type: str) -> Dict[str, str]:
        """Contexto descriptivo para cada operación de Tipo B"""
        contexts = {
            "perfil_usuario": {"categoria": "Perfil", "descripcion": "Gestión de perfil", "prioridad": "alta"},
            "servicios_usuario": {"categoria": "Servicios", "descripcion": "Consulta de servicios activos", "prioridad": "alta"},
            "actividades_usuario": {"categoria": "Actividades", "descripcion": "Historial de actividades", "prioridad": "media"},
            "checkin_b": {"categoria": "Acceso", "descripcion": "Check-in/Check-out", "prioridad": "alta"},
            "reserva_clase": {"categoria": "Reservas", "descripcion": "Reservas de clases", "prioridad": "media"},
            "pago_servicio": {"categoria": "Pagos", "descripcion": "Procesamiento de pagos", "prioridad": "alta"},
            "actualizar_perfil": {"categoria": "Perfil", "descripcion": "Actualización de información", "prioridad": "media"},
            "cancelar_servicio": {"categoria": "Servicios", "descripcion": "Cancelaciones de servicios", "prioridad": "media"},
            "reportes_usuario": {"categoria": "Reportes", "descripcion": "Reportes personales", "prioridad": "baja"},
            "estadisticas_usuario": {"categoria": "Estadísticas", "descripcion": "Estadísticas de uso", "prioridad": "media"}
        }

        return contexts.get(operation_type, {"categoria": "General", "descripcion": "Operación genérica", "prioridad": "baja"})


# Instancia global
tipo_b_rate_limiter = TipoBRateLimiter()


# Middleware específico para Tipo B
class TipoBRateLimitMiddleware:
    """Middleware de rate limiting específico para Tipo B"""

    def __init__(self, app):
        self.app = app
        self.rate_limiter = tipo_b_rate_limiter

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        request = Request(scope, receive)
        rate_limit_info = await self.rate_limiter.check_tipo_b_rate_limit(request)

        headers = {}
        if rate_limit_info["allowed"]:
            headers.update({
                "X-RateLimit-Limit": str(rate_limit_info["limit"]),
                "X-RateLimit-Remaining": str(rate_limit_info["remaining"]),
                "X-RateLimit-Reset": str(rate_limit_info["reset"]),
                "X-TipoB-Operation": rate_limit_info["operation_type"],
                "X-TipoB-Categoria": rate_limit_info["tipo_b_context"]["categoria"]
            })
        else:
            headers.update({
                "X-RateLimit-Limit": str(rate_limit_info["limit"]),
                "X-RateLimit-Remaining": "0",
                "X-RateLimit-Reset": str(rate_limit_info["reset"]),
                "Retry-After": str(rate_limit_info["retry_after"]),
                "X-TipoB-Operation": rate_limit_info["operation_type"],
                "X-TipoB-Categoria": rate_limit_info["tipo_b_context"]["categoria"]
            })

            from fastapi.responses import JSONResponse
            response = JSONResponse(
                status_code=429,
                content={
                    "error": "Rate limit exceeded",
                    "message": f"Límite excedido para '{rate_limit_info['operation_type']}' en categoría '{rate_limit_info['tipo_b_context']['categoria']}'.",
                    "detalles": rate_limit_info["tipo_b_context"]
                },
                headers=headers
            )
            await response(scope, receive, send)
            return

        async def wrapped_send(message):
            if message["type"] == "http.response.start":
                headers_list = list(message.get("headers", []))
                for name, value in headers.items():
                    headers_list.append((name.encode(), value.encode()))
                message["headers"] = headers_list
            await send(message)

        await self.app(scope, receive, wrapped_send)

tipo_b_metrics = None
