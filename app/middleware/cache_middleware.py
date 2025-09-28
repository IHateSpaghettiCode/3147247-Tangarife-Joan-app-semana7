
"""
Cache Middleware para Tipo B - Academia de Música
FICHA 3147247 - Práctica 23: Redis Caching

Middleware de cache universal aplicable a cualquier tipo de API.
"""

from fastapi import Request, Response
from fastapi.responses import JSONResponse
import json
import hashlib
from app.cache.redis_config import redis_manager

class CacheMiddleware:
    """Middleware de cache universal para FastAPI"""

    def __init__(self, app, cache_enabled: bool = True):
        self.app = app
        self.cache_enabled = cache_enabled

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http" or not self.cache_enabled:
            await self.app(scope, receive, send)
            return

        request = Request(scope, receive)

        if request.method == "GET" and redis_manager.redis:
            cache_key = self._generate_cache_key(request)
            cached_response = await redis_manager.get(cache_key)

            if cached_response:
                # Servir desde cache
                response_data = json.loads(cached_response)
                response = JSONResponse(content=response_data)

                # Agregar header indicando que viene del cache
                async def send_with_cache_header(message):
                    if message["type"] == "http.response.start":
                        headers = list(message.get("headers", []))
                        headers.append((b"X-Cache-Status", b"HIT"))
                        message["headers"] = headers
                    await send(message)

                await response(scope, receive, send_with_cache_header)
                return

        # Para POST, PUT, PATCH o DELETE → invalidar cache relacionado
        if request.method in ["POST", "PUT", "PATCH", "DELETE"]:
            await self._invalidate_relevant_cache(request)

        await self.app(scope, receive, send)

    def _generate_cache_key(self, request: Request) -> str:
        """Generar clave de cache basada en URL y query params"""
        url_with_params = str(request.url)
        key_hash = hashlib.md5(url_with_params.encode()).hexdigest()
        return f"response:{key_hash}"

    async def _invalidate_relevant_cache(self, request: Request):
        """Invalidar cache relevante basado en el endpoint"""
        path = request.url.path.lower()

        # Invalidar cache de estudiantes si es endpoint de usuarios
        if "/usuarios" in path or "/estudiantes" in path:
            path_parts = path.split("/")
            if len(path_parts) > 2:
                try:
                    user_id = int(path_parts[-1])
                    # Invalidar cache del usuario específico
                    from repo_semana7.app.cache.tipo_b_cache import TipoBCache
                    await TipoBCache.invalidate_usuario(user_id)
                except (ValueError, IndexError):
                    pass

        # Invalidar cache de cursos de música
        elif "/cursos" in path or "/clases" in path:
            # Aquí podrías implementar lógica específica para invalidar cursos
            pass


class CacheResponseMiddleware:
    """Middleware para cachear responses automáticamente"""

    def __init__(self, app, cache_ttl: int = 300):
        self.app = app
        self.cache_ttl = cache_ttl

    async def __call__(self, scope, receive, send):
        if scope["type"] == "http":
            request = Request(scope, receive)

            if request.method == "GET":
                response_body = []
                response_status = None
                response_headers = []

                async def capture_response(message):
                    nonlocal response_status, response_headers
                    if message["type"] == "http.response.start":
                        response_status = message["status"]
                        response_headers = message.get("headers", [])
                    elif message["type"] == "http.response.body":
                        response_body.append(message.get("body", b""))
                    await send(message)

                await self.app(scope, receive, capture_response)

                if response_status == 200 and response_body:
                    try:
                        response_content = b"".join(response_body).decode()
                        json_data = json.loads(response_content)

                        cache_key = self._generate_cache_key(request)
                        await redis_manager.set(cache_key, response_content, self.cache_ttl)

                    except (json.JSONDecodeError, UnicodeDecodeError):
                        pass

                return

        await self.app(scope, receive, send)

    def _generate_cache_key(self, request: Request) -> str:
        """Generar clave de cache"""
        url_with_params = str(request.url)
        key_hash = hashlib.md5(url_with_params.encode()).hexdigest()
        return f"response:{key_hash}"

