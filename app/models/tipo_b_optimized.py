"""
Modelos Optimizados para Tipo B - Servicios de Usuario (Academia de Música MelodíaPro)
FICHA 3147247 - Práctica 24: Optimización de Base de Datos

Modelos SQLAlchemy optimizados con índices estratégicos para perfiles, servicios y actividades de usuarios.
"""

from sqlalchemy import Column, Integer, String, DateTime, Text, Boolean, Index, JSON, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func

Base = declarative_base()

class PerfilUsuario(Base):
    __tablename__ = "perfiles_usuarios"

    id = Column(Integer, primary_key=True, index=True)
    usuario_id = Column(Integer, unique=True, index=True)  # FK a tabla de usuarios
    nombre = Column(String(255), index=True)
    email = Column(String(255), unique=True, index=True)
    tipo_usuario = Column(String(50), index=True)  # premium, standard, basic
    estado = Column(String(50), index=True)  # activo, inactivo, suspendido
    fecha_registro = Column(DateTime, default=func.now(), index=True)
    ultimo_acceso = Column(DateTime, index=True)
    preferencias = Column(JSON)  # {"notificaciones": true, "idioma": "es"}

    __table_args__ = (
        Index('idx_tipo_estado', 'tipo_usuario', 'estado'),
        Index('idx_email_estado', 'email', 'estado'),
        Index('idx_ultimo_acceso', 'ultimo_acceso'),
        Index('idx_fecha_tipo', 'fecha_registro', 'tipo_usuario'),
    )

class ServicioUsuario(Base):
    __tablename__ = "servicios_usuarios"

    id = Column(Integer, primary_key=True)
    usuario_id = Column(Integer, ForeignKey('perfiles_usuarios.usuario_id'), index=True)
    servicio_tipo = Column(String(100), index=True)  # clases_individuales, ensambles, teoria_musical
    servicio_id = Column(Integer, index=True)  # ID específico del servicio
    estado = Column(String(50), index=True)  # activo, expirado, cancelado
    fecha_asignacion = Column(DateTime, default=func.now(), index=True)
    fecha_vencimiento = Column(DateTime, index=True)
    parametros = Column(JSON)  # {"instrumento": "piano", "profesor": "Laura", "nivel": "intermedio"}
    activo = Column(Boolean, default=True, index=True)

    __table_args__ = (
        Index('idx_usuario_tipo', 'usuario_id', 'servicio_tipo'),
        Index('idx_usuario_activo', 'usuario_id', 'activo'),
        Index('idx_vencimiento_activo', 'fecha_vencimiento', 'activo'),
        Index('idx_servicio_tipo_id', 'servicio_tipo', 'servicio_id'),
        Index('idx_fecha_asignacion', 'fecha_asignacion'),
    )

class ActividadUsuario(Base):
    __tablename__ = "actividades_usuarios"

    id = Column(Integer, primary_key=True)
    usuario_id = Column(Integer, ForeignKey('perfiles_usuarios.usuario_id'), index=True)
    tipo_actividad = Column(String(100), index=True)  # ensayo, recital, clase, pago
    descripcion = Column(Text)
    timestamp = Column(DateTime, default=func.now(), index=True)
    datos_extra = Column(JSON)  # {"duracion": 90, "instrumento": "guitarra", "notas": "ejercicio de escalas"}

    __table_args__ = (
        Index('idx_usuario_timestamp', 'usuario_id', 'timestamp'),
        Index('idx_tipo_timestamp', 'tipo_actividad', 'timestamp'),
        Index('idx_usuario_reciente', 'usuario_id', 'timestamp', postgresql_using='DESC'),
        Index('idx_tipo_usuario', 'tipo_actividad', 'usuario_id'),
    )

class ClaseUsuario(Base):
    __tablename__ = "clases_usuarios"

    id = Column(Integer, primary_key=True)
    usuario_id = Column(Integer, ForeignKey('perfiles_usuarios.usuario_id'), index=True)
    clase_nombre = Column(String(100), index=True)  # Nombre de la clase
    profesor = Column(String(100), index=True)
    fecha_clase = Column(DateTime, default=func.now(), index=True)
    duracion_min = Column(Integer)
    estado = Column(String(50), index=True)  # programada, cancelada, completada

    __table_args__ = (
        Index('idx_usuario_fecha', 'usuario_id', 'fecha_clase'),
        Index('idx_clase_profesor', 'clase_nombre', 'profesor'),
    )

class DatabaseConfig:
    """Configuración universal para optimización de DB"""

    DATABASE_URL = "postgresql+asyncpg://user:password@localhost/academia_musica"
    # Para desarrollo: "sqlite+aiosqlite:///melodiapro.db"

    POOL_SIZE = 20
    MAX_OVERFLOW = 10
    ECHO = False

    INDEXES_ENABLED = True
