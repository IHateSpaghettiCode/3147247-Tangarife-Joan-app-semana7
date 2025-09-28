"""
Decoradores de Cache para Tipo B - Gimnasio FitnessPro
FICHA 3147247 - Práctica 23: Redis Caching

Decoradores para cachear resultados de funciones.
"""

from functools import wraps
import json
import hashlib
from app.cache.redis_config import redis_manager
from app.cache.tipo_b_cache import TipoBCache  # ✅ Import correcto y directo


def cache_result(expire: int = 300, key_prefix: str = ""):
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            func_name = func.__name__
            args_str = str(args) + str(sorted(kwargs.items()))
            cache_key = f"{key_prefix}:{func_name}:{hashlib.md5(args_str.encode()).hexdigest()}"

            cached = await redis_manager.get(cache_key)
            if cached:
                return json.loads(cached)

            result = await func(*args, **kwargs)
            await redis_manager.set(cache_key, json.dumps(result), expire)
            return result
        return wrapper
    return decorator


def cache_user_data(user_id_param: str = "user_id", expire: int = 600):
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            user_id = kwargs.get(user_id_param)
            if user_id is None and len(args) > 1:
                user_id = args[1]

            if not user_id:
                return await func(*args, **kwargs)

            cache_key = f"user_data:{func.__name__}:{user_id}"
            cached = await redis_manager.get(cache_key)
            if cached:
                return json.loads(cached)

            result = await func(*args, **kwargs)
            await redis_manager.set(cache_key, json.dumps(result), expire)
            return result
        return wrapper
    return decorator


def invalidate_cache(pattern: str):
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            result = await func(*args, **kwargs)
            await redis_manager.clear_pattern(pattern)
            return result
        return wrapper
    return decorator


def invalidate_user_cache(user_id_param: str = "user_id"):
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            user_id = kwargs.get(user_id_param)
            if user_id is None and len(args) > 1:
                user_id = args[1]

            result = await func(*args, **kwargs)

            if user_id:
                await TipoBCache.invalidate_usuario(user_id)  # ✅ Ahora Tipo B

            return result
        return wrapper
    return decorator


# -----------------------
# Decoradores específicos
# -----------------------

def cache_perfil_usuario(expire: int = 1200):
    return cache_user_data("user_id", expire)


def cache_servicios_usuario(expire: int = 600):
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            user_id = kwargs.get("user_id") or (args[1] if len(args) > 1 else None)

            if user_id:
                cached = await TipoBCache.get_servicios_usuario(user_id)
                if cached:
                    return cached

            result = await func(*args, **kwargs)

            if user_id:
                await TipoBCache.set_servicios_usuario(user_id, result, expire)

            return result
        return wrapper
    return decorator


def invalidate_perfil_usuario():
    return invalidate_user_cache("user_id")


def invalidate_servicios_usuario():
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            user_id = kwargs.get("user_id") or (args[1] if len(args) > 1 else None)

            result = await func(*args, **kwargs)

            if user_id:
                await TipoBCache.invalidate_servicios_usuario(user_id)  # ✅ Ahora Tipo B

            return result
        return wrapper
    return decorator
