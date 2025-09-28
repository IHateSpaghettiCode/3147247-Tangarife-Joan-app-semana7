"""
Tests para el sistema de monitoreo - Práctica 26
FICHA 3147247 - Monitoring y Profiling

Tests para métricas, alertas, dashboard y profiling.
"""

import pytest
import asyncio
import time
from unittest.mock import Mock, patch, AsyncMock
from fastapi.testclient import TestClient

# Import modules to test
from app.monitoring.metrics_collector import metrics_collector, UniversalMetricsCollector
from app.cache.tipo_b_cache import TipoBCache
from app.middleware.tipo_b_rate_limiter import tipo_b_metrics
from app.monitoring.alerts import alert_manager, AlertRule, AlertType, AlertSeverity
from app.monitoring.profiler import performance_profiler, PerformanceProfiler
from app.monitoring.dashboard import dashboard_router
from app.main import app

class TestUniversalMetricsCollector:
    """Tests para el colector universal de métricas"""

    def setup_method(self):
        """Setup para cada test"""
        self.collector = UniversalMetricsCollector()

    def test_initialization(self):
        """Test inicialización del colector"""
        assert self.collector.registry is not None
        assert hasattr(self.collector, 'http_requests_total')
        assert hasattr(self.collector, 'cpu_usage')

    def test_record_http_request(self):
        """Test registro de petición HTTP"""
        self.collector.record_http_request("GET", "/test", 200, 0.1)

        metrics = self.collector.get_metrics_dict()
        assert "http_requests_total" in metrics

    def test_record_cache_operations(self):
        """Test registro de operaciones de cache"""
        self.collector.record_cache_hit("redis")
        self.collector.record_cache_miss("redis")

        metrics = self.collector.get_metrics_dict()
        assert self.collector.cache_hit_ratio.labels(cache_type="redis")._value == 0.5

    def test_record_errors(self):
        """Test registro de errores"""
        self.collector.record_error("ValueError", "/test")

        metrics = self.collector.get_metrics_dict()
        assert "errors_total" in metrics

    def test_get_metrics_format(self):
        """Test formato de métricas Prometheus"""
        metrics = self.collector.get_metrics()
        assert isinstance(metrics, str)
        assert "# HELP" in metrics or "# TYPE" in metrics

class TestTipoBMetrics:
    """Tests para métricas específicas de Tipo B"""

    def test_record_usuario_operations(self):
        """Test registro de operaciones de usuario"""
        tipo_b_metrics.record_operacion_perfil("consulta")
        tipo_b_metrics.record_operacion_servicios("actualizacion")

        assert tipo_b_metrics.operaciones_perfil.labels(operacion="consulta")._value == 1
        assert tipo_b_metrics.operaciones_servicios.labels(operacion="actualizacion")._value == 1

    def test_record_checkin(self):
        """Test registro de check-in"""
        tipo_b_metrics.record_checkin()
        assert tipo_b_metrics.checkins_total._value == 1

    def test_record_pago(self):
        """Test registro de pago"""
        tipo_b_metrics.record_pago(50.0)
        assert tipo_b_metrics.pagos_total._value == 1
        assert tipo_b_metrics.pagos_monto._value == 50.0

    def test_cache_hits(self):
        """Test registro de hits de cache"""
        tipo_b_metrics.record_cache_hit_perfil()
        tipo_b_metrics.record_cache_hit_servicios()

        assert tipo_b_metrics.cache_perfil_hits._value == 1
        assert tipo_b_metrics.cache_servicios_hits._value == 1

    def test_response_time_recording(self):
        """Test registro de tiempos de respuesta"""
        tipo_b_metrics.record_response_time_perfil(0.05)
        tipo_b_metrics.record_response_time_servicios(0.08)

        assert len(tipo_b_metrics.response_time_perfil._samples()) > 0
        assert len(tipo_b_metrics.response_time_servicios._samples()) > 0

class TestAlertManager:
    """Tests para el gestor de alertas"""

    def setup_method(self):
        self.alert_manager = alert_manager

    def test_add_alert_rule(self):
        rule = AlertRule(
            name="test_rule",
            alert_type=AlertType.PERFORMANCE,
            severity=AlertSeverity.MEDIUM,
            condition=lambda metrics: metrics.get("cpu_usage", 0) > 50,
            message_template="CPU usage high: {cpu_usage}%",
            cooldown_seconds=300
        )
        self.alert_manager.add_alert_rule(rule)
        assert any(r.name == "test_rule" for r in self.alert_manager.alert_rules)

    @pytest.mark.asyncio
    async def test_trigger_alert(self):
        rule = AlertRule(
            name="test_trigger",
            alert_type=AlertType.PERFORMANCE,
            severity=AlertSeverity.HIGH,
            condition=lambda metrics: True,
            message_template="Test alert triggered",
            cooldown_seconds=1
        )
        self.alert_manager.add_alert_rule(rule)

        metrics = {"cpu_usage": 90}
        await self.alert_manager._trigger_alert(rule, metrics)

        assert len(self.alert_manager.active_alerts) > 0
        alert_id = list(self.alert_manager.active_alerts.keys())[0]
        assert self.alert_manager.active_alerts[alert_id].message == "Test alert triggered"

    def test_resolve_alert(self):
        from app.monitoring.alerts import Alert
        alert_id = "test_alert_123"
        alert = Alert(
            id=alert_id,
            rule_name="test_rule",
            alert_type=AlertType.PERFORMANCE,
            severity=AlertSeverity.MEDIUM,
            message="Test alert",
            details={},
            timestamp=time.time()
        )
        self.alert_manager.active_alerts[alert_id] = alert
        self.alert_manager.resolve_alert(alert_id)

        assert alert_id not in self.alert_manager.active_alerts
        assert alert.resolved

class TestPerformanceProfiler:
    """Tests para el profiler de performance"""

    def setup_method(self):
        self.profiler = PerformanceProfiler()

    def test_profile_context(self):
        with self.profiler.profile_context("test_function"):
            time.sleep(0.01)

        assert "test_function" in self.profiler.profile_data
        profile_data = self.profiler.profile_data["test_function"]
        assert profile_data["duration"] > 0

    def test_memory_tracking(self):
        self.profiler.start_memory_tracking()
        test_list = [i for i in range(1000)]
        self.profiler.stop_memory_tracking()
        assert len(self.profiler.memory_snapshots) > 0

    def test_get_profile_report(self):
        with self.profiler.profile_context("test_report"):
            pass
        report = self.profiler.get_profile_report("test_report")
        assert "test_report" in report

    def test_get_all_profiles_summary(self):
        with self.profiler.profile_context("profile1"):
            pass
        with self.profiler.profile_context("profile2"):
            pass
        summary = self.profiler.get_all_profiles_summary()
        assert "profile1" in summary and "profile2" in summary

class TestDashboardAPI:
    """Tests para la API del dashboard"""

    def setup_method(self):
        self.client = TestClient(app)

    def test_dashboard_page(self):
        response = self.client.get("/api/dashboard/")
        assert response.status_code == 200
        assert "Dashboard" in response.text

    def test_dashboard_data_endpoint(self):
        response = self.client.get("/api/dashboard/data")
        assert response.status_code == 200
        data = response.json()
        assert "usuarios_activos" in data
        assert "servicios_activos" in data
        assert "timestamp" in data

    def test_metrics_summary_endpoint(self):
        response = self.client.get("/api/dashboard/metrics/summary")
        assert response.status_code == 200
        data = response.json()
        assert "system" in data
        assert "tipo_b" in data

    def test_alerts_endpoint(self):
        response = self.client.get("/api/dashboard/alerts")
        assert response.status_code == 200
        data = response.json()
        assert "active" in data
        assert "history" in data

    def test_performance_profiles_endpoint(self):
        response = self.client.get("/api/dashboard/performance/profile")
        assert response.status_code == 200
        data = response.json()
        assert "profiles" in data
        assert "total_profiles" in data

class TestIntegration:
    """Tests de integración"""

    def setup_method(self):
        self.client = TestClient(app)

    def test_full_monitoring_flow(self):
        for i in range(5):
            response = self.client.get("/")
            assert response.status_code == 200

        response = self.client.get("/metrics")
        assert response.status_code == 200
        assert "http_requests_total" in response.text

        response = self.client.get("/api/dashboard/data")
        assert response.status_code == 200
        assert isinstance(response.json(), dict)

    def test_health_endpoint_with_monitoring(self):
        response = self.client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert "redis_status" in data
        assert "tipo_b" in data

if __name__ == "__main__":
    pytest.main([__file__])
