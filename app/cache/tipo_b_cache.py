
"""
Cache para Tipo B - Academia Musical Armonía
FICHA 3147247 - Práctica: Redis Caching

Implementación de cache para perfiles, clases y actividades de estudiantes.
"""

import json
from typing import List, Dict, Optional
from app.cache.redis_config import redis_manager

class MusicBCache:
    """Cache específico para operaciones de estudiantes (Tipo B)"""

    # -------------------------
    # PERFIL DE ESTUDIANTE
    # -------------------------
    @staticmethod
    async def get_perfil_estudiante(estudiante_id: int) -> Optional[Dict]:
        """Obtener perfil de estudiante desde cache"""
        key = f"music_b:perfil:{estudiante_id}"
        cached = await redis_manager.get(key)
        if cached:
            return json.loads(cached)
        return None

    @staticmethod
    async def set_perfil_estudiante(estudiante_id: int, perfil: Dict, expire: int = 1200):
        """Guardar perfil de estudiante (20 min - datos moderadamente dinámicos)"""
        key = f"music_b:perfil:{estudiante_id}"
        await redis_manager.set(key, json.dumps(perfil), expire)

    # -------------------------
    # CLASES DEL ESTUDIANTE
    # -------------------------
    @staticmethod
    async def get_clases_estudiante(estudiante_id: int) -> Optional[List[Dict]]:
        """Obtener clases inscritas del estudiante"""
        key = f"music_b:clases:{estudiante_id}"
        cached = await redis_manager.get(key)
        if cached:
            return json.loads(cached)
        return None

    @staticmethod
    async def set_clases_estudiante(estudiante_id: int, clases: List[Dict], expire: int = 600):
        """Guardar clases de estudiante (10 min - cambian frecuentemente)"""
        key = f"music_b:clases:{estudiante_id}"
        await redis_manager.set(key, json.dumps(clases), expire)

    # -------------------------
    # ACTIVIDADES DEL ESTUDIANTE
    # -------------------------
    @staticmethod
    async def get_actividades_estudiante(estudiante_id: int) -> Optional[List[Dict]]:
        """Obtener actividades (recitales, conciertos, etc.) del estudiante"""
        key = f"music_b:actividades:{estudiante_id}"
        cached = await redis_manager.get(key)
        if cached:
            return json.loads(cached)
        return None

    @staticmethod
    async def set_actividades_estudiante(estudiante_id: int, actividades: List[Dict], expire: int = 300):
        """Guardar actividades del estudiante (5 min - datos muy dinámicos)"""
        key = f"music_b:actividades:{estudiante_id}"
        await redis_manager.set(key, json.dumps(actividades), expire)

    # -------------------------
    # PERFILES POR TIPO
    # -------------------------
    @staticmethod
    async def get_perfiles_by_tipo(tipo_usuario: str) -> Optional[List[Dict]]:
        """Obtener perfiles de estudiantes por tipo (ej: avanzados, principiantes)"""
        key = f"music_b:perfiles_tipo:{tipo_usuario}"
        cached = await redis_manager.get(key)
        if cached:
            return json.loads(cached)
        return None

    @staticmethod
    async def set_perfiles_by_tipo(tipo_usuario: str, perfiles: List[Dict], expire: int = 1800):
        """Guardar perfiles por tipo (30 min - datos relativamente estáticos)"""
        key = f"music_b:perfiles_tipo:{tipo_usuario}"
        await redis_manager.set(key, json.dumps(perfiles), expire)

    # -------------------------
    # INVALIDACIÓN DE CACHE
    # -------------------------
    @staticmethod
    async def invalidate_estudiante(estudiante_id: int):
        """Invalidar todo el cache de un estudiante"""
        pattern = f"music_b:*:{estudiante_id}*"
        await redis_manager.clear_pattern(pattern)
        print(f"🧹 Cache invalidado para estudiante {estudiante_id}")

    @staticmethod
    async def invalidate_clases_estudiante(estudiante_id: int):
        """Invalidar solo cache de clases del estudiante"""
        key = f"music_b:clases:{estudiante_id}"
        await redis_manager.delete(key)

    @staticmethod
    async def invalidate_actividades_estudiante(estudiante_id: int):
        """Invalidar solo cache de actividades del estudiante"""
        key = f"music_b:actividades:{estudiante_id}"
        await redis_manager.delete(key)

    @staticmethod
    async def invalidate_tipo_usuario(tipo_usuario: str):
        """Invalidar cache de perfiles por tipo"""
        key = f"music_b:perfiles_tipo:{tipo_usuario}"
        await redis_manager.delete(key)

    # -------------------------
    # MÉTRICAS DEL CACHE
    # -------------------------
    @staticmethod
    async def get_cache_stats() -> Dict[str, int]:
        """Obtener estadísticas básicas del cache (Tipo B)"""
        # Placeholder: en real usar Redis INFO o contadores
        return {
            "perfiles_cached": 0,
            "clases_cached": 0,
            "actividades_cached": 0,
            "tipos_cached": 0
        }
    
TipoBCache = MusicBCache 

