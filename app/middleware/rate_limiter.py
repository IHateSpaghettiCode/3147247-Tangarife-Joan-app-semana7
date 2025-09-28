"""
Rate Limiter Universal para FastAPI
FICHA 3147247 - Práctica 25: Middleware Rate Limiting

Rate limiter genérico aplicable a cualquier tipo de API con Redis backend.
"""

from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware
from fastapi import Request, Response, HTTPException
from fastapi.responses import JSONResponse
import redis.asyncio as aioredis
import time
from typing import Dict, Optional, Callable
import json
import hashlib

class UniversalRateLimiter:
    """Rate limiter universal aplicable a cualquier tipo de API"""

    def __init__(self, redis_url: str = "redis://localhost:6379"):
        self.redis_url = redis_url
        self.redis_client: Optional[aioredis.Redis] = None
        self.use_redis = True

        # Fallback en memoria para cuando Redis no esté disponible
        self.memory_store: Dict[str, list] = {}

        # Límites genéricos por tipo de operación
        self.rate_limits = {
            "default": "100/minute",
            "read_operations": "200/minute",
            "write_operations": "50/minute",
            "heavy_operations": "10/minute",
            "auth_operations": "20/minute",
            "search_operations": "30/minute",
            "admin_operations": "5/minute"
        }

        # Headers personalizados
        self.headers = {
            "X-RateLimit-Limit": "X-RateLimit-Limit",
            "X-RateLimit-Remaining": "X-RateLimit-Remaining",
            "X-RateLimit-Reset": "X-RateLimit-Reset",
            "Retry-After": "Retry-After"
        }

    async def setup(self):
        """Inicializar conexión Redis"""
        try:
            self.redis_client = aioredis.from_url(
                self.redis_url,
                encoding="utf-8",
                decode_responses=True
            )
            self.use_redis = True
        except Exception as e:
            print(f"⚠️  Redis not available: {e}")
            print("ℹ️  Using in-memory rate limiting")
            self.use_redis = False

    async def check_rate_limit(
        self,
        identifier: str,
        operation_type: str = "default",
        window_seconds: int = 60
    ) -> Dict[str, any]:
        """Verificar límite de tasa genérico"""

        if not self.redis_client:
            await self.setup()

        current_time = int(time.time())
        window_start = current_time - window_seconds

        # Clave única para el límite
        key = f"ratelimit:{operation_type}:{identifier}"

        # Obtener límite para el tipo de operación
        limit_str = self.rate_limits.get(operation_type, self.rate_limits["default"])
        limit = int(limit_str.split('/')[0])  # Extraer número del límite

        if self.use_redis and self.redis_client:
            # Usar Redis si está disponible
            try:
                # Contar requests en la ventana
                request_count = await self.redis_client.zcount(key, window_start, current_time)

                # Verificar si excede el límite
                if request_count >= limit:
                    # Calcular tiempo de espera
                    oldest_request = await self.redis_client.zrange(key, 0, 0, withscores=True)
                    if oldest_request:
                        reset_time = int(oldest_request[0][1]) + window_seconds
                        retry_after = max(0, reset_time - current_time)
                    else:
                        retry_after = window_seconds

                    return {
                        "allowed": False,
                        "remaining": 0,
                        "reset": current_time + retry_after,
                        "retry_after": retry_after,
                        "limit": limit
                    }

                # Agregar request actual
                await self.redis_client.zadd(key, {str(current_time): current_time})

                # Limpiar requests antiguos
                await self.redis_client.zremrangebyscore(key, 0, window_start)

                # Establecer expiración de la clave
                await self.redis_client.expire(key, window_seconds * 2)

                # Calcular tiempo hasta reset
                reset_time = current_time + window_seconds

                return {
                    "allowed": True,
                    "remaining": limit - request_count - 1,
                    "reset": reset_time,
                    "retry_after": 0,
                    "limit": limit
                }
            except Exception as e:
                print(f"⚠️  Redis error: {e}, falling back to memory")
                self.use_redis = False

        # Fallback a memoria si Redis no está disponible
        if key not in self.memory_store:
            self.memory_store[key] = []

        # Limpiar requests antiguos
        self.memory_store[key] = [
            timestamp for timestamp in self.memory_store[key]
            if timestamp > window_start
        ]

        request_count = len(self.memory_store[key])

        # Verificar si excede el límite
        if request_count >= limit:
            # Calcular tiempo de espera
            if self.memory_store[key]:
                oldest_request = min(self.memory_store[key])
                reset_time = oldest_request + window_seconds
                retry_after = max(0, reset_time - current_time)
            else:
                retry_after = window_seconds

            return {
                "allowed": False,
                "remaining": 0,
                "reset": current_time + retry_after,
                "retry_after": retry_after,
                "limit": limit
            }

        # Agregar request actual
        self.memory_store[key].append(current_time)

        # Calcular tiempo hasta reset
        reset_time = current_time + window_seconds

        return {
            "allowed": True,
            "remaining": limit - request_count - 1,
            "reset": reset_time,
            "retry_after": 0,
            "limit": limit
        }

    async def get_rate_limit_info(
        self,
        identifier: str,
        operation_type: str = "default"
    ) -> Dict[str, any]:
        """Obtener información de rate limit sin consumir"""
        return await self.check_rate_limit(identifier, operation_type)

    def get_operation_type(self, request: Request) -> str:
        """Determinar tipo de operación basado en la request"""
        path = request.url.path
        method = request.method

        # Operaciones de escritura
        if method in ["POST", "PUT", "PATCH", "DELETE"]:
            if "/auth" in path or "/login" in path:
                return "auth_operations"
            return "write_operations"

        # Operaciones de búsqueda
        if "/search" in path or "/filter" in path:
            return "search_operations"

        # Operaciones pesadas
        if "/reports" in path or "/analytics" in path or "/export" in path:
            return "heavy_operations"

        # Operaciones admin
        if "/admin" in path:
            return "admin_operations"

        # Default: operaciones de lectura
        return "read_operations"

    def get_identifier(self, request: Request) -> str:
        """Obtener identificador único para rate limiting"""
        # Usar IP por defecto
        identifier = get_remote_address(request)

        # Si hay usuario autenticado, usar user_id (en implementación real)
        # user_id = getattr(request.state, 'user_id', None)
        # if user_id:
        #     identifier = f"user:{user_id}"

        return identifier

# Instancia global
universal_rate_limiter = UniversalRateLimiter()

# Handler personalizado para rate limit exceeded
async def custom_rate_limit_handler(request: Request, exc: RateLimitExceeded):
    """Handler personalizado para errores de rate limit"""
    return JSONResponse(
        status_code=429,
        content={
            "error": "Rate limit exceeded",
            "message": "Demasiadas solicitudes. Por favor, espere antes de intentar nuevamente.",
            "retry_after": exc.retry_after if hasattr(exc, 'retry_after') else 60
        },
        headers={
            "Retry-After": str(exc.retry_after if hasattr(exc, 'retry_after') else 60)
        }
    )

# Middleware personalizado para rate limiting
class CustomRateLimitMiddleware:
    """Middleware personalizado para rate limiting con Redis"""

    def __init__(self, app, redis_url: str = "redis://localhost:6379"):
        self.app = app
        self.rate_limiter = UniversalRateLimiter(redis_url)

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        # Crear request object
        request = Request(scope, receive)

        # Determinar tipo de operación e identificador
        operation_type = self.rate_limiter.get_operation_type(request)
        identifier = self.rate_limiter.get_identifier(request)

        # Verificar rate limit
        rate_limit_info = await self.rate_limiter.check_rate_limit(
            identifier, operation_type
        )

        # Preparar headers de respuesta
        headers = {}
        if rate_limit_info["allowed"]:
            headers.update({
                "X-RateLimit-Limit": str(rate_limit_info["limit"]),
                "X-RateLimit-Remaining": str(rate_limit_info["remaining"]),
                "X-RateLimit-Reset": str(rate_limit_info["reset"])
            })
        else:
            headers.update({
                "X-RateLimit-Limit": str(rate_limit_info["limit"]),
                "X-RateLimit-Remaining": "0",
                "X-RateLimit-Reset": str(rate_limit_info["reset"]),
                "Retry-After": str(rate_limit_info["retry_after"])
            })

        if not rate_limit_info["allowed"]:
            # Rate limit excedido
            response = JSONResponse(
                status_code=429,
                content={
                    "error": "Rate limit exceeded",
                    "message": f"Demasiadas solicitudes de tipo '{operation_type}'. Intente nuevamente en {rate_limit_info['retry_after']} segundos.",
                    "operation_type": operation_type,
                    "retry_after": rate_limit_info["retry_after"]
                },
                headers=headers
            )

            await response(scope, receive, send)
        else:
            # Continuar con la request, agregando headers
            async def wrapped_send(message):
                if message["type"] == "http.response.start":
                    headers_list = list(message.get("headers", []))
                    for header_name, header_value in headers.items():
                        headers_list.append((header_name.encode(), header_value.encode()))
                    message["headers"] = headers_list
                await send(message)

            await self.app(scope, receive, wrapped_send)
