
"""
Sistema de Alertas para FastAPI - Academia de Música MelodíaPro
FICHA 3147247 - Práctica 26: Monitoring y Profiling

Sistema de alertas configurable para detectar problemas de performance
y métricas clave en la academia de música.
"""

import asyncio
import time
import logging
from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass
from enum import Enum
import json

logger = logging.getLogger("alerts")

class AlertSeverity(Enum):
    """Severidad de las alertas"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class AlertType(Enum):
    """Tipos de alertas"""
    PERFORMANCE = "performance"
    ERROR_RATE = "error_rate"
    RESOURCE_USAGE = "resource_usage"
    CACHE_ISSUES = "cache_issues"
    DATABASE_ISSUES = "database_issues"
    RATE_LIMITING = "rate_limiting"
    BUSINESS_METRICS = "business_metrics"  # métricas de negocio (ej: reservas, clases, pagos)

@dataclass
class AlertRule:
    """Regla de alerta"""
    name: str
    alert_type: AlertType
    severity: AlertSeverity
    condition: Callable[[Dict[str, Any]], bool]
    message_template: str
    cooldown_seconds: int = 300
    enabled: bool = True

@dataclass
class Alert:
    """Alerta generada"""
    id: str
    rule_name: str
    alert_type: AlertType
    severity: AlertSeverity
    message: str
    details: Dict[str, Any]
    timestamp: float
    resolved: bool = False
    resolved_at: Optional[float] = None

class AlertManager:
    """Gestor de alertas para la academia de música"""

    def __init__(self):
        self.alert_rules: List[AlertRule] = []
        self.active_alerts: Dict[str, Alert] = {}
        self.alert_history: List[Alert] = []
        self.max_history = 1000
        self.notification_handlers: List[Callable[[Alert], None]] = []

        # Configurar reglas por defecto
        self._setup_default_rules()
        self.monitoring_active = False

    def _setup_default_rules(self):
        """Reglas por defecto para monitoreo de la academia"""

        # Uso alto de CPU
        self.add_alert_rule(AlertRule(
            name="high_cpu_usage",
            alert_type=AlertType.RESOURCE_USAGE,
            severity=AlertSeverity.HIGH,
            condition=lambda metrics: metrics.get("cpu_usage", 0) > 90,
            message_template="Uso de CPU muy alto en el sistema: {cpu_usage:.1f}%",
            cooldown_seconds=600
        ))

        # Uso alto de memoria
        self.add_alert_rule(AlertRule(
            name="high_memory_usage",
            alert_type=AlertType.RESOURCE_USAGE,
            severity=AlertSeverity.HIGH,
            condition=lambda metrics: metrics.get("memory_usage_percent", 0) > 85,
            message_template="Uso de memoria muy alto: {memory_usage_percent:.1f}%",
            cooldown_seconds=600
        ))

        # Ratio de errores en la plataforma (ejemplo: fallos al reservar clases)
        self.add_alert_rule(AlertRule(
            name="high_error_rate",
            alert_type=AlertType.ERROR_RATE,
            severity=AlertSeverity.MEDIUM,
            condition=lambda metrics: self._calculate_error_rate(metrics) > 0.05,
            message_template="Ratio de errores alto en la plataforma: {error_rate:.2f}%",
            cooldown_seconds=300
        ))

        # Cache con bajo hit ratio
        self.add_alert_rule(AlertRule(
            name="low_cache_hit_ratio",
            alert_type=AlertType.CACHE_ISSUES,
            severity=AlertSeverity.MEDIUM,
            condition=lambda metrics: metrics.get("cache_hit_ratio", 1.0) < 0.7,
            message_template="Cache poco eficiente: hit ratio {cache_hit_ratio:.2f}%",
            cooldown_seconds=900
        ))

        # Consultas de DB lentas (ej: historial de clases, ensayos, pagos)
        self.add_alert_rule(AlertRule(
            name="slow_db_queries",
            alert_type=AlertType.DATABASE_ISSUES,
            severity=AlertSeverity.MEDIUM,
            condition=lambda metrics: metrics.get("avg_db_query_time", 0) > 0.5,
            message_template="Consultas de DB lentas: {avg_db_query_time:.3f}s promedio",
            cooldown_seconds=600
        ))

        # Excesivos rate limits (muchos accesos fallidos a la plataforma)
        self.add_alert_rule(AlertRule(
            name="high_rate_limiting",
            alert_type=AlertType.RATE_LIMITING,
            severity=AlertSeverity.MEDIUM,
            condition=lambda metrics: metrics.get("rate_limit_hits_per_minute", 0) > 10,
            message_template="Demasiados bloqueos de acceso: {rate_limit_hits_per_minute:.0f}/min",
            cooldown_seconds=300
        ))

    def add_alert_rule(self, rule: AlertRule):
        """Agregar regla"""
        self.alert_rules.append(rule)
        logger.info(f"Regla de alerta agregada: {rule.name}")

    def add_notification_handler(self, handler: Callable[[Alert], None]):
        """Agregar handler de notificación"""
        self.notification_handlers.append(handler)

    async def start_monitoring(self):
        """Iniciar monitoreo"""
        self.monitoring_active = True
        logger.info("Sistema de alertas iniciado en la academia de música")
        asyncio.create_task(self._monitor_alerts())

    async def stop_monitoring(self):
        """Detener monitoreo"""
        self.monitoring_active = False
        logger.info("Sistema de alertas detenido")

    async def _monitor_alerts(self):
        """Monitoreo continuo"""
        while self.monitoring_active:
            try:
                current_metrics = await self._get_current_metrics()

                for rule in self.alert_rules:
                    if rule.enabled and rule.condition(current_metrics):
                        await self._trigger_alert(rule, current_metrics)

                await self._resolve_expired_alerts(current_metrics)

            except Exception as e:
                logger.error(f"Error en monitoreo de alertas: {e}")

            await asyncio.sleep(60)

    async def _get_current_metrics(self) -> Dict[str, Any]:
        """Métricas actuales (simuladas)"""
        return {
            "cpu_usage": 45.0,
            "memory_usage_percent": 60.0,
            "cache_hit_ratio": 0.85,
            "avg_db_query_time": 0.1,
            "rate_limit_hits_per_minute": 2,
            "total_requests": 100,
            "total_errors": 2,
            "timestamp": time.time()
        }

    def _calculate_error_rate(self, metrics: Dict[str, Any]) -> float:
        total_requests = metrics.get("total_requests", 0)
        total_errors = metrics.get("total_errors", 0)
        return (total_errors / total_requests) if total_requests > 0 else 0.0

    async def _trigger_alert(self, rule: AlertRule, metrics: Dict[str, Any]):
        """Generar alerta"""
        alert_id = f"{rule.name}_{int(time.time())}"

        if alert_id in self.active_alerts:
            last_alert = self.active_alerts[alert_id]
            if time.time() - last_alert.timestamp < rule.cooldown_seconds:
                return

        message = rule.message_template.format(**metrics)
        alert = Alert(
            id=alert_id,
            rule_name=rule.name,
            alert_type=rule.alert_type,
            severity=rule.severity,
            message=message,
            details=metrics,
            timestamp=time.time()
        )

        self.active_alerts[alert_id] = alert
        self.alert_history.append(alert)
        if len(self.alert_history) > self.max_history:
            self.alert_history.pop(0)

        logger.warning(f"ALERTA [{rule.severity.value.upper()}]: {message}")

        for handler in self.notification_handlers:
            try:
                await handler(alert)
            except Exception as e:
                logger.error(f"Error en handler: {e}")

    async def _resolve_expired_alerts(self, current_metrics: Dict[str, Any]):
        """Resolver alertas inactivas"""
        to_resolve = []
        for alert_id, alert in self.active_alerts.items():
            rule = next((r for r in self.alert_rules if r.name == alert.rule_name), None)
            if rule and not rule.condition(current_metrics):
                alert.resolved = True
                alert.resolved_at = time.time()
                to_resolve.append(alert_id)
                logger.info(f"ALERTA RESUELTA: {alert.message}")

        for alert_id in to_resolve:
            del self.active_alerts[alert_id]

    def get_active_alerts(self) -> List[Alert]:
        return list(self.active_alerts.values())

    def get_alert_history(self, limit: int = 50) -> List[Alert]:
        return self.alert_history[-limit:]

    def resolve_alert(self, alert_id: str):
        if alert_id in self.active_alerts:
            alert = self.active_alerts[alert_id]
            alert.resolved = True
            alert.resolved_at = time.time()
            del self.active_alerts[alert_id]
            logger.info(f"Alerta resuelta manualmente: {alert.message}")

# Instancia global
alert_manager = AlertManager()

# Handler por consola
async def console_notification_handler(alert: Alert):
    severity_emoji = {
        AlertSeverity.LOW: "ℹ️",
        AlertSeverity.MEDIUM: "⚠️",
        AlertSeverity.HIGH: "🚨",
        AlertSeverity.CRITICAL: "🔥"
    }
    emoji = severity_emoji.get(alert.severity, "❓")
    print(f"{emoji} ALERTA {alert.severity.value.upper()}: {alert.message}")
    print(f"   Detalles: {json.dumps(alert.details, indent=2)}")

alert_manager.add_notification_handler(console_notification_handler)

