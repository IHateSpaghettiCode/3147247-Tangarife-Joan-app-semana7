"""
Métricas Específicas para Tipo B - Servicios de Usuario
FICHA 3147247 - Práctica 26: Monitoring y Profiling

Adaptación de Tipo C a Tipo B: métricas centralizadas y retornos en dict
"""

from prometheus_client import Counter, Histogram, Gauge
import time
from typing import Dict, Any, Optional

# ===============================================
# CLASE DE MÉTRICAS TIPO B
# ===============================================
class TipoBMetrics:
    """Métricas específicas para operaciones de Tipo B"""

    def __init__(self):
        # Métricas de usuarios
        self.usuarios_activos = Gauge(
            'tipo_b_usuarios_activos_total',
            'Total usuarios activos en el sistema'
        )
        self.usuarios_por_tipo = Gauge(
            'tipo_b_usuarios_por_tipo',
            'Usuarios activos por tipo de membresía',
            ['tipo_usuario']
        )

        # Métricas de servicios
        self.servicios_activos = Gauge(
            'tipo_b_servicios_activos_total',
            'Total servicios activos'
        )
        self.servicios_por_tipo = Gauge(
            'tipo_b_servicios_por_tipo',
            'Servicios activos por tipo',
            ['tipo_servicio']
        )
        self.servicios_por_vencer = Gauge(
            'tipo_b_servicios_por_vencer_total',
            'Servicios próximos a vencer'
        )

        # Métricas de actividades
        self.actividades_hoy = Counter(
            'tipo_b_actividades_hoy_total',
            'Total actividades realizadas hoy'
        )
        self.actividades_por_tipo = Counter(
            'tipo_b_actividades_por_tipo_total',
            'Actividades por tipo',
            ['tipo_actividad']
        )

        # Métricas de operaciones
        self.operaciones_perfil = Counter(
            'tipo_b_operaciones_perfil_total',
            'Operaciones de perfil de usuario',
            ['operacion']
        )
        self.operaciones_servicios = Counter(
            'tipo_b_operaciones_servicios_total',
            'Operaciones de servicios',
            ['operacion']
        )
        self.operaciones_actividades = Counter(
            'tipo_b_operaciones_actividades_total',
            'Operaciones de actividades',
            ['operacion']
        )

        # Check-ins
        self.checkins_total = Counter(
            'tipo_b_checkins_total',
            'Total check-ins al sistema'
        )
        self.checkins_por_hora = Counter(
            'tipo_b_checkins_por_hora',
            'Check-ins por hora del día',
            ['hora']
        )

        # Pagos
        self.pagos_total = Counter(
            'tipo_b_pagos_total',
            'Total pagos procesados'
        )
        self.pagos_monto = Counter(
            'tipo_b_pagos_monto_total',
            'Monto total de pagos'
        )

        # Métricas de performance
        self.response_time_perfil = Histogram(
            'tipo_b_response_time_perfil_seconds',
            'Tiempo de respuesta para operaciones de perfil'
        )
        self.response_time_servicios = Histogram(
            'tipo_b_response_time_servicios_seconds',
            'Tiempo de respuesta para operaciones de servicios'
        )

        # Errores
        self.errores_perfil = Counter(
            'tipo_b_errores_perfil_total',
            'Errores en operaciones de perfil',
            ['tipo_error']
        )
        self.errores_servicios = Counter(
            'tipo_b_errores_servicios_total',
            'Errores en operaciones de servicios',
            ['tipo_error']
        )

    # ===============================================
    # MÉTODOS PARA ACTUALIZAR MÉTRICAS
    # ===============================================
    def record_usuario_activo(self, tipo_usuario: str):
        self.usuarios_por_tipo.labels(tipo_usuario=tipo_usuario).inc()

    def record_servicio_activo(self, tipo_servicio: str):
        self.servicios_por_tipo.labels(tipo_servicio=tipo_servicio).inc()

    def record_actividad(self, tipo_actividad: str):
        self.actividades_por_tipo.labels(tipo_actividad=tipo_actividad).inc()
        self.actividades_hoy.inc()

    def record_operacion_perfil(self, operacion: str):
        self.operaciones_perfil.labels(operacion=operacion).inc()

    def record_operacion_servicios(self, operacion: str):
        self.operaciones_servicios.labels(operacion=operacion).inc()

    def record_operacion_actividades(self, operacion: str):
        self.operaciones_actividades.labels(operacion=operacion).inc()

    def record_checkin(self):
        self.checkins_total.inc()
        hora_actual = time.strftime("%H")
        self.checkins_por_hora.labels(hora=hora_actual).inc()

    def record_pago(self, monto: float):
        self.pagos_total.inc()
        self.pagos_monto.inc(monto)

    def record_response_time_perfil(self, duration: float):
        self.response_time_perfil.observe(duration)

    def record_response_time_servicios(self, duration: float):
        self.response_time_servicios.observe(duration)

    def record_error_perfil(self, tipo_error: str):
        self.errores_perfil.labels(tipo_error=tipo_error).inc()

    def record_error_servicios(self, tipo_error: str):
        self.errores_servicios.labels(tipo_error=tipo_error).inc()

    # ===============================================
    # RESUMEN TIPO B
    # ===============================================
    def get_metrics_summary(self) -> Dict[str, Any]:
        """Retorna resumen tipo B de métricas"""
        return {
            "usuarios_activos": self.usuarios_activos._value.get(),
            "servicios_activos": self.servicios_activos._value.get(),
            "servicios_por_vencer": self.servicios_por_vencer._value.get(),
            "actividades_hoy": self.actividades_hoy._value.get(),
            "checkins_total": self.checkins_total._value.get(),
            "pagos_total": self.pagos_total._value.get(),
            "timestamp": time.time()
        }

# ===============================================
# INSTANCIA GLOBAL TIPO B
# ===============================================
tipo_b_metrics = TipoBMetrics()

# ===============================================
# HELPERS
# ===============================================
def record_tipo_b_operation(operation_type: str, **kwargs):
    if operation_type == "perfil":
        tipo_b_metrics.record_operacion_perfil(kwargs.get("operacion", "consulta"))
    elif operation_type == "servicios":
        tipo_b_metrics.record_operacion_servicios(kwargs.get("operacion", "consulta"))
    elif operation_type == "actividades":
        tipo_b_metrics.record_operacion_actividades(kwargs.get("operacion", "consulta"))
    elif operation_type == "checkin":
        tipo_b_metrics.record_checkin()
    elif operation_type == "pago":
        tipo_b_metrics.record_pago(kwargs.get("monto", 0.0))

def record_tipo_b_error(operation_type: str, error_type: str):
    if operation_type == "perfil":
        tipo_b_metrics.record_error_perfil(error_type)
    elif operation_type == "servicios":
        tipo_b_metrics.record_error_servicios(error_type)
