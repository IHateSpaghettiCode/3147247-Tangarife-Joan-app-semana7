# app/cache/tipo_b_cache.py
"""
Cache Redis para Tipo B - Servicios de Usuario
"""

import json
from app.cache.redis_config import redis_manager

class TipoBCache:
    PREFIX = "tipo_b"

    @classmethod
    async def set_perfil_usuario(cls, user_id: int, data: dict, expire: int = 300):
        key = f"{cls.PREFIX}:perfil:{user_id}"
        await redis_manager.set(key, json.dumps(data), expire)

    @classmethod
    async def get_perfil_usuario(cls, user_id: int):
        key = f"{cls.PREFIX}:perfil:{user_id}"
        data = await redis_manager.get(key)
        return json.loads(data) if data else None

    @classmethod
    async def set_servicios_usuario(cls, user_id: int, servicios: list, expire: int = 300):
        key = f"{cls.PREFIX}:servicios:{user_id}"
        await redis_manager.set(key, json.dumps(servicios), expire)

    @classmethod
    async def get_servicios_usuario(cls, user_id: int):
        key = f"{cls.PREFIX}:servicios:{user_id}"
        data = await redis_manager.get(key)
        return json.loads(data) if data else None

    @classmethod
    async def set_actividades_usuario(cls, user_id: int, actividades: list, expire: int = 300):
        key = f"{cls.PREFIX}:actividades:{user_id}"
        await redis_manager.set(key, json.dumps(actividades), expire)

    @classmethod
    async def get_actividades_usuario(cls, user_id: int):
        key = f"{cls.PREFIX}:actividades:{user_id}"
        data = await redis_manager.get(key)
        return json.loads(data) if data else None

    @classmethod
    async def invalidate_usuario(cls, user_id: int):
        keys = [
            f"{cls.PREFIX}:perfil:{user_id}",
            f"{cls.PREFIX}:servicios:{user_id}",
            f"{cls.PREFIX}:actividades:{user_id}"
        ]
        for key in keys:
            await redis_manager.delete(key)

    @classmethod
    async def set_perfiles_by_tipo(cls, tipo: str, perfiles: list, expire: int = 300):
        key = f"{cls.PREFIX}:perfiles_tipo:{tipo}"
        await redis_manager.set(key, json.dumps(perfiles), expire)

    @classmethod
    async def get_perfiles_by_tipo(cls, tipo: str):
        key = f"{cls.PREFIX}:perfiles_tipo:{tipo}"
        data = await redis_manager.get(key)
        return json.loads(data) if data else None
