
"""
Consultas Optimizadas para Tipo B - Servicios de Usuario (Academia de Música)
FICHA 3147247 - Práctica 24: Optimización de Base de Datos

Consultas SQLAlchemy optimizadas usando índices estratégicos para operaciones de usuarios.
"""

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_, func, desc
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from app.models.tipo_b_optimized import PerfilUsuario, ServicioUsuario, ClaseUsuario

class TipoBQueries:
    """Consultas optimizadas para operaciones de usuarios en la Academia de Música"""

    @staticmethod
    async def get_perfil_usuario_optimized(
        session: AsyncSession,
        usuario_id: int
    ) -> Optional[PerfilUsuario]:
        """Obtener perfil de usuario con índice único en usuario_id"""
        query = select(PerfilUsuario).where(PerfilUsuario.usuario_id == usuario_id)
        result = await session.execute(query)
        return result.scalar_one_or_none()

    @staticmethod
    async def get_perfiles_by_tipo_optimized(
        session: AsyncSession,
        tipo_usuario: str,
        estado: str = "activo",
        limit: int = 100
    ) -> List[PerfilUsuario]:
        """Obtener perfiles por tipo usando índice compuesto tipo_estado"""
        query = select(PerfilUsuario).where(
            and_(
                PerfilUsuario.tipo_usuario == tipo_usuario,
                PerfilUsuario.estado == estado
            )
        ).order_by(desc(PerfilUsuario.fecha_registro)).limit(limit)

        result = await session.execute(query)
        return result.scalars().all()

    @staticmethod
    async def get_servicios_usuario_optimized(
        session: AsyncSession,
        usuario_id: int,
        activo: bool = True
    ) -> List[ServicioUsuario]:
        """Obtener servicios de usuario usando índice compuesto usuario_activo"""
        query = select(ServicioUsuario).where(
            and_(
                ServicioUsuario.usuario_id == usuario_id,
                ServicioUsuario.activo == activo
            )
        ).order_by(desc(ServicioUsuario.fecha_asignacion))

        result = await session.execute(query)
        return result.scalars().all()

    @staticmethod
    async def get_servicios_por_vencer_optimized(
        session: AsyncSession,
        dias: int = 7
    ) -> List[ServicioUsuario]:
        """Obtener servicios próximos a vencer usando índice vencimiento_activo"""
        fecha_limite = datetime.now() + timedelta(days=dias)

        query = select(ServicioUsuario).where(
            and_(
                ServicioUsuario.fecha_vencimiento <= fecha_limite,
                ServicioUsuario.activo == True,
                ServicioUsuario.estado == "activo"
            )
        ).order_by(ServicioUsuario.fecha_vencimiento)

        result = await session.execute(query)
        return result.scalars().all()

    @staticmethod
    async def get_clases_usuario_optimized(
        session: AsyncSession,
        usuario_id: int,
        limit: int = 10,
        tipo_clase: Optional[str] = None
    ) -> List[ClaseUsuario]:
        """Obtener clases recientes usando índice usuario_timestamp"""
        query = select(ClaseUsuario).where(
            ClaseUsuario.usuario_id == usuario_id
        )

        if tipo_clase:
            query = query.where(ClaseUsuario.tipo_clase == tipo_clase)

        query = query.order_by(desc(ClaseUsuario.timestamp)).limit(limit)

        result = await session.execute(query)
        return result.scalars().all()

    @staticmethod
    async def get_estadisticas_usuario_optimized(
        session: AsyncSession,
        usuario_id: int,
        dias: int = 30
    ) -> Dict[str, Any]:
        """Obtener estadísticas de usuario usando índices optimizados"""
        fecha_limite = datetime.now() - timedelta(days=dias)

        # Contar clases por tipo
        clases_query = select(
            ClaseUsuario.tipo_clase,
            func.count(ClaseUsuario.id).label('total')
        ).where(
            and_(
                ClaseUsuario.usuario_id == usuario_id,
                ClaseUsuario.timestamp >= fecha_limite
            )
        ).group_by(ClaseUsuario.tipo_clase)

        clases_result = await session.execute(clases_query)
        clases_stats = {row.tipo_clase: row.total for row in clases_result}

        # Contar servicios activos
        servicios_query = select(func.count(ServicioUsuario.id)).where(
            and_(
                ServicioUsuario.usuario_id == usuario_id,
                ServicioUsuario.activo == True,
                ServicioUsuario.estado == "activo"
            )
        )

        servicios_result = await session.execute(servicios_query)
        servicios_activos = servicios_result.scalar()

        return {
            "usuario_id": usuario_id,
            "periodo_dias": dias,
            "clases_por_tipo": clases_stats,
            "servicios_activos": servicios_activos,
            "total_clases": sum(clases_stats.values())
        }

    @staticmethod
    async def search_usuarios_optimized(
        session: AsyncSession,
        search_term: str,
        tipo_usuario: Optional[str] = None,
        estado: str = "activo"
    ) -> List[PerfilUsuario]:
        """Búsqueda de usuarios usando índices apropiados"""
        query = select(PerfilUsuario).where(
            and_(
                PerfilUsuario.estado == estado,
                or_(
                    PerfilUsuario.nombre.ilike(f"%{search_term}%"),
                    PerfilUsuario.email.ilike(f"%{search_term}%")
                )
            )
        )

        if tipo_usuario:
            query = query.where(PerfilUsuario.tipo_usuario == tipo_usuario)

        query = query.order_by(PerfilUsuario.nombre).limit(50)

        result = await session.execute(query)
        return result.scalars().all()

    @staticmethod
    async def get_usuarios_recientes_optimized(
        session: AsyncSession,
        dias: int = 7
    ) -> List[PerfilUsuario]:
        """Obtener usuarios registrados recientemente usando índice fecha_tipo"""
        fecha_limite = datetime.now() - timedelta(days=dias)

        query = select(PerfilUsuario).where(
            and_(
                PerfilUsuario.fecha_registro >= fecha_limite,
                PerfilUsuario.estado == "activo"
            )
        ).order_by(desc(PerfilUsuario.fecha_registro))

        result = await session.execute(query)
        return result.scalars().all()

    @staticmethod
    async def get_dashboard_stats_optimized(session: AsyncSession) -> Dict[str, Any]:
        """Estadísticas para dashboard usando consultas optimizadas"""
        # Usuarios por tipo
        usuarios_por_tipo_query = select(
            PerfilUsuario.tipo_usuario,
            func.count(PerfilUsuario.id).label('total')
        ).where(PerfilUsuario.estado == "activo").group_by(PerfilUsuario.tipo_usuario)

        usuarios_result = await session.execute(usuarios_por_tipo_query)
        usuarios_por_tipo = {row.tipo_usuario: row.total for row in usuarios_result}

        # Servicios próximos a vencer (7 días)
        servicios_vencer_query = select(func.count(ServicioUsuario.id)).where(
            and_(
                ServicioUsuario.fecha_vencimiento <= datetime.now() + timedelta(days=7),
                ServicioUsuario.activo == True,
                ServicioUsuario.estado == "activo"
            )
        )

        servicios_vencer_result = await session.execute(servicios_vencer_query)
        servicios_por_vencer = servicios_vencer_result.scalar()

        # Clases de hoy
        hoy = datetime.now().date()
        clases_hoy_query = select(func.count(ClaseUsuario.id)).where(
            func.date(ClaseUsuario.timestamp) == hoy
        )

        clases_hoy_result = await session.execute(clases_hoy_query)
        clases_hoy = clases_hoy_result.scalar()

        return {
            "usuarios_por_tipo": usuarios_por_tipo,
            "total_usuarios_activos": sum(usuarios_por_tipo.values()),
            "servicios_por_vencer_7_dias": servicios_por_vencer,
            "clases_hoy": clases_hoy,
            "timestamp": datetime.now().isoformat()
        }

