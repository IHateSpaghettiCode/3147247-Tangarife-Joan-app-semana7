"""
Middleware de Logging de Performance para FastAPI
FICHA 3147247 - Práctica 25: Middleware Rate Limiting

Middleware para logging de performance y métricas de requests
en el contexto de la Academia de Música (Tipo B).
"""

import time
import logging
from typing import Callable
from fastapi import Request
import json

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("performance_logger")

class PerformanceLoggingMiddleware:
    """Middleware para logging de performance de requests"""

    def __init__(self, app, log_level: str = "INFO"):
        self.app = app
        self.log_level = log_level
        self.request_count = 0
        self.total_response_time = 0.0

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        # Incrementar contador de requests
        self.request_count += 1

        request = Request(scope, receive)

        start_time = time.time()
        request_id = f"req_{self.request_count}_{int(start_time)}"

        if self.log_level in ["INFO", "DEBUG"]:
            logger.info(f"[{request_id}] REQUEST: {request.method} {request.url.path} from {request.client.host}")

        status_code = 500
        operation_type = self._get_operation_type(request)

        async def wrapped_send(message):
            nonlocal status_code
            if message["type"] == "http.response.start":
                status_code = int(message["status"])
            await send(message)

        try:
            await self.app(scope, receive, wrapped_send)

            duration = time.time() - start_time
            self.total_response_time += duration

            log_data = {
                "request_id": request_id,
                "method": request.method,
                "path": request.url.path,
                "query_params": str(request.url.query),
                "client_ip": request.client.host if request.client else "unknown",
                "user_agent": request.headers.get("user-agent", "unknown"),
                "status_code": status_code,
                "duration": round(duration, 3),
                "operation_type": operation_type,
                "tipo_b_category": self._get_tipo_b_category(operation_type),
                "timestamp": time.time()
            }

            if self.log_level == "DEBUG":
                logger.debug(f"[{request_id}] RESPONSE: {json.dumps(log_data, indent=2)}")
            elif self.log_level == "INFO":
                logger.info(
                    f"[{request_id}] {request.method} {request.url.path} "
                    f"-> {status_code} ({duration:.3f}s) "
                    f"[{operation_type}]"
                )
            elif self.log_level == "WARNING" and duration > 1.0:
                logger.warning(
                    f"[{request_id}] SLOW REQUEST: {request.method} {request.url.path} "
                    f"took {duration:.3f}s"
                )

        except Exception as e:
            duration = time.time() - start_time
            logger.error(f"[{request_id}] ERROR: {str(e)} (duration: {duration:.3f}s)")
            raise

    def _get_operation_type(self, request: Request) -> str:
        """Determinar tipo de operación basado en la request (Academia de Música)"""
        path = request.url.path
        method = request.method

        # Operaciones específicas de Tipo B
        if "/perfil" in path or "/profile" in path:
            return "perfil_estudiante"
        elif "/cursos" in path or "/clases" in path:
            return "curso_musical"
        elif "/inscripciones" in path or "/enrollments" in path:
            return "inscripcion"
        elif "/reservas" in path or "/bookings" in path:
            return "reserva_aula"
        elif "/pagos" in path or "/payments" in path:
            return "pago_curso"
        elif "/reportes" in path or "/reports" in path:
            return "reportes_estudiante"
        elif "/estadisticas" in path or "/stats" in path:
            return "estadisticas_academia"

        # Operaciones genéricas
        elif method == "GET":
            return "read_operation"
        elif method in ["POST", "PUT", "PATCH"]:
            return "write_operation"
        elif method == "DELETE":
            return "delete_operation"

        return "unknown_operation"

    def _get_tipo_b_category(self, operation_type: str) -> str:
        """Obtener categoría de Tipo B para el tipo de operación"""
        categories = {
            "perfil_estudiante": "Perfil",
            "curso_musical": "Cursos",
            "inscripcion": "Inscripciones",
            "reserva_aula": "Reservas",
            "pago_curso": "Pagos",
            "reportes_estudiante": "Reportes",
            "estadisticas_academia": "Estadísticas",
            "read_operation": "Lectura",
            "write_operation": "Escritura",
            "delete_operation": "Eliminación"
        }
        return categories.get(operation_type, "General")

    def get_performance_stats(self) -> dict:
        """Obtener estadísticas de performance"""
        avg_response_time = self.total_response_time / self.request_count if self.request_count > 0 else 0

        return {
            "total_requests": self.request_count,
            "total_response_time": round(self.total_response_time, 3),
            "avg_response_time": round(avg_response_time, 3),
            "requests_per_second": round(self.request_count / time.time(), 2) if time.time() > 0 else 0
        }


# Función helper para logging personalizado
def log_performance_event(event_type: str, details: dict, level: str = "INFO"):
    """Función helper para logging de eventos de performance"""
    log_data = {
        "event_type": event_type,
        "details": details,
        "timestamp": time.time()
    }

    message = f"PERFORMANCE EVENT [{event_type}]: {json.dumps(log_data)}"

    if level == "DEBUG":
        logger.debug(message)
    elif level == "INFO":
        logger.info(message)
    elif level == "WARNING":
        logger.warning(message)
    elif level == "ERROR":
        logger.error(message)


# Decorador para logging de funciones
def performance_log(func):
    """Decorador para logging de performance de funciones"""
    async def wrapper(*args, **kwargs):
        start_time = time.time()
        func_name = func.__name__

        try:
            result = await func(*args, **kwargs)
            duration = time.time() - start_time

            log_performance_event(
                "function_call",
                {
                    "function": func_name,
                    "duration": round(duration, 3),
                    "success": True
                }
            )
            return result

        except Exception as e:
            duration = time.time() - start_time
            log_performance_event(
                "function_call",
                {
                    "function": func_name,
                    "duration": round(duration, 3),
                    "success": False,
                    "error": str(e)
                },
                "ERROR"
            )
            raise

    return wrapper
