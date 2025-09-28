
"""
Colector de Métricas Prometheus para FastAPI
FICHA 3147247 - Práctica 26: Monitoring y Profiling

Tipo B - Métricas persistentes para API con base de datos y caché
"""

from prometheus_client import Counter, Histogram, Gauge, generate_latest
from prometheus_client import CollectorRegistry, CONTENT_TYPE_LATEST
import psutil
import time
from typing import Dict, Any
from fastapi.responses import PlainTextResponse
import threading

class PersistentMetricsCollector:
    """Colector de métricas persistentes para API con DB y caché"""

    def __init__(self):
        self.registry = CollectorRegistry()

        # HTTP
        self.http_requests_total = Counter(
            'http_requests_total',
            'Total HTTP requests',
            ['method', 'endpoint', 'status_code'],
            registry=self.registry
        )
        self.http_request_duration = Histogram(
            'http_request_duration_seconds',
            'HTTP request duration in seconds',
            ['method', 'endpoint'],
            registry=self.registry
        )

        # Sistema
        self.cpu_usage = Gauge(
            'cpu_usage_percent',
            'CPU usage percentage',
            registry=self.registry
        )
        self.memory_usage = Gauge(
            'memory_usage_bytes',
            'Memory usage in bytes',
            registry=self.registry
        )
        self.disk_usage = Gauge(
            'disk_usage_percent',
            'Disk usage percentage',
            registry=self.registry
        )

        # Caché
        self.cache_hits = Counter(
            'cache_hits_total',
            'Total cache hits',
            ['cache_type'],
            registry=self.registry
        )
        self.cache_misses = Counter(
            'cache_misses_total',
            'Total cache misses',
            ['cache_type'],
            registry=self.registry
        )
        self.cache_hit_ratio = Gauge(
            'cache_hit_ratio',
            'Cache hit ratio (0-1)',
            ['cache_type'],
            registry=self.registry
        )

        # Base de datos
        self.db_connections_active = Gauge(
            'db_connections_active',
            'Number of active database connections',
            registry=self.registry
        )
        self.db_query_duration = Histogram(
            'db_query_duration_seconds',
            'Database query duration in seconds',
            ['query_type'],
            registry=self.registry
        )

        # Errores
        self.errors_total = Counter(
            'errors_total',
            'Total errors',
            ['error_type', 'endpoint'],
            registry=self.registry
        )

        # Iniciar thread para métricas de sistema
        self._start_system_metrics_updater()

    def _start_system_metrics_updater(self):
        """Actualizar métricas de sistema cada 30s"""
        def update():
            while True:
                try:
                    self.cpu_usage.set(psutil.cpu_percent(interval=1))
                    memory = psutil.virtual_memory()
                    self.memory_usage.set(memory.used)
                    disk = psutil.disk_usage('/')
                    self.disk_usage.set(disk.percent)
                except Exception as e:
                    print(f"Error actualizando métricas de sistema: {e}")
                time.sleep(30)
        threading.Thread(target=update, daemon=True).start()

    # Registro de eventos
    def record_http_request(self, method: str, endpoint: str, status_code: int, duration: float):
        self.http_requests_total.labels(method=method, endpoint=endpoint, status_code=status_code).inc()
        self.http_request_duration.labels(method=method, endpoint=endpoint).observe(duration)

    def record_cache_hit(self, cache_type: str = "redis"):
        self.cache_hits.labels(cache_type=cache_type).inc()
        self._update_cache_ratio(cache_type)

    def record_cache_miss(self, cache_type: str = "redis"):
        self.cache_misses.labels(cache_type=cache_type).inc()
        self._update_cache_ratio(cache_type)

    def _update_cache_ratio(self, cache_type: str):
        hits = self.cache_hits.labels(cache_type=cache_type)._value
        misses = self.cache_misses.labels(cache_type=cache_type)._value
        total = hits + misses
        if total > 0:
            self.cache_hit_ratio.labels(cache_type=cache_type).set(hits / total)

    def record_db_query(self, query_type: str, duration: float):
        self.db_query_duration.labels(query_type=query_type).observe(duration)

    def record_error(self, error_type: str, endpoint: str = "unknown"):
        self.errors_total.labels(error_type=error_type, endpoint=endpoint).inc()

    # Exportar métricas
    def get_metrics(self) -> str:
        return generate_latest(self.registry).decode('utf-8')

    def get_metrics_dict(self) -> Dict[str, Any]:
        return {
            "http_requests_total": self.http_requests_total._metrics,
            "cache_hits": self.cache_hits._metrics,
            "cache_misses": self.cache_misses._metrics,
            "errors_total": self.errors_total._metrics,
            "cpu_usage": self.cpu_usage._value,
            "memory_usage": self.memory_usage._value,
            "disk_usage": self.disk_usage._value
        }

# Middleware para recolección automática
class MetricsMiddleware:
    def __init__(self, app, metrics_collector: PersistentMetricsCollector):
        self.app = app
        self.metrics = metrics_collector

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        start_time = time.time()
        status_code = 200

        async def wrapped_send(message):
            nonlocal status_code
            if message["type"] == "http.response.start":
                status_code = int(message["status"])
            await send(message)

        try:
            await self.app(scope, receive, wrapped_send)
            duration = time.time() - start_time
            method = scope["method"]
            endpoint = scope["path"]
            self.metrics.record_http_request(method, endpoint, status_code, duration)
        except Exception as e:
            endpoint = scope["path"]
            self.metrics.record_error(type(e).__name__, endpoint=endpoint)
            raise

# Instancia global
metrics_collector = PersistentMetricsCollector()

# Endpoint de métricas
async def metrics_endpoint():
    return PlainTextResponse(
        content=metrics_collector.get_metrics(),
        media_type=CONTENT_TYPE_LATEST
    )

UniversalMetricsCollector = PersistentMetricsCollector
