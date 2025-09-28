"""
Redis Configuration for Tipo B 
FICHA 3147247 - Práctica 23: Redis Caching

Configuración centralizada de Redis para caching de Tipo B.
"""

import redis.asyncio as aioredis
from typing import Optional
import os
from dotenv import load_dotenv

load_dotenv()


class RedisManager:
    """Gestor de Redis para caching Tipo B"""

    def __init__(self):
        self.redis: Optional[aioredis.Redis] = None

    async def connect(self):
        """Conectar a Redis"""
        try:
            self.redis = aioredis.from_url(
                os.getenv("REDIS_URL", "redis://localhost:6379"),
                encoding="utf-8",
                decode_responses=True
            )
            # Test connection
            await self.redis.ping()
            print("✅ Redis Tipo B conectado exitosamente")
        except Exception as e:
            print(f"❌ Error conectando a Redis: {e}")
            self.redis = None

    async def disconnect(self):
        """Desconectar de Redis"""
        if self.redis:
            await self.redis.close()
            print("🔌 Redis desconectado")

    async def get(self, key: str) -> Optional[str]:
        """Obtener valor del cache"""
        if not self.redis:
            return None
        try:
            return await self.redis.get(key)
        except Exception as e:
            print(f"Error obteniendo clave {key}: {e}")
            return None

    async def set(self, key: str, value: str, expire: int = 300):
        """Guardar valor en cache con expiración"""
        if not self.redis:
            return
        try:
            await self.redis.set(key, value, ex=expire)
        except Exception as e:
            print(f"Error guardando clave {key}: {e}")

    async def delete(self, key: str):
        """Eliminar clave del cache"""
        if not self.redis:
            return
        try:
            await self.redis.delete(key)
        except Exception as e:
            print(f"Error eliminando clave {key}: {e}")

    async def clear_pattern(self, pattern: str):
        """Eliminar todas las claves que coincidan con un patrón"""
        if not self.redis:
            return
        try:
            keys = await self.redis.keys(pattern)
            if keys:
                await self.redis.delete(*keys)
                print(f"🧹 Eliminadas {len(keys)} claves con patrón {pattern}")
        except Exception as e:
            print(f"Error limpiando patrón {pattern}: {e}")

    async def exists(self, key: str) -> bool:
        """Verificar si existe una clave"""
        if not self.redis:
            return False
        try:
            return await self.redis.exists(key) > 0
        except Exception as e:
            print(f"Error verificando existencia de {key}: {e}")
            return False

    async def get_ttl(self, key: str) -> int:
        """Obtener TTL de una clave"""
        if not self.redis:
            return -1
        try:
            return await self.redis.ttl(key)
        except Exception as e:
            print(f"Error obteniendo TTL de {key}: {e}")
            return -1


# Instancia global
redis_manager = RedisManager()
