"""
Profiler de Performance para FastAPI - Tipo B
FICHA 3147247 - Práctica 26: Monitoring y Profiling

Adaptación de tipo C a tipo B: resultados retornados en dict, 
instancia global de profiler y centralización de datos.
"""

import cProfile
import pstats
import io
import time
import asyncio
from typing import Dict, List, Any, Optional, Callable
from functools import wraps
import tracemalloc
import psutil
from contextlib import contextmanager

# ===============================================
# CLASE PROFILER
# ===============================================
class PerformanceProfiler:
    """Profiler avanzado de performance - tipo B"""

    def __init__(self):
        self.profiles: Dict[str, pstats.Stats] = {}
        self.memory_snapshots: List[tracemalloc.Snapshot] = []
        self.profile_data: Dict[str, Any] = {}
        self.max_snapshots = 10

    @contextmanager
    def profile_context(self, name: str):
        """Context manager para profiling"""
        profiler = cProfile.Profile()
        profiler.enable()

        start_time = time.time()
        start_memory = psutil.Process().memory_info().rss

        try:
            yield
        finally:
            end_time = time.time()
            end_memory = psutil.Process().memory_info().rss
            profiler.disable()

            # Guardar stats
            stats = pstats.Stats(profiler)
            stats.sort_stats('cumulative')
            self.profiles[name] = stats

            # Guardar datos de performance
            self.profile_data[name] = {
                "duration": end_time - start_time,
                "memory_delta_mb": (end_memory - start_memory) / 1024 / 1024,
                "cpu_percent": psutil.cpu_percent(),
                "timestamp": time.time()
            }

    # -----------------------------
    # Memory tracking
    # -----------------------------
    def start_memory_tracking(self):
        tracemalloc.start()
        self.memory_snapshots.clear()

    def stop_memory_tracking(self):
        if tracemalloc.is_tracing():
            snapshot = tracemalloc.take_snapshot()
            self.memory_snapshots.append(snapshot)
            if len(self.memory_snapshots) > self.max_snapshots:
                self.memory_snapshots.pop(0)
            tracemalloc.stop()

    def get_memory_report(self) -> Dict[str, Any]:
        """Retorna reporte de memoria en dict"""
        if not self.memory_snapshots:
            return {"error": "No hay snapshots de memoria disponibles"}

        latest_snapshot = self.memory_snapshots[-1]
        top_stats = latest_snapshot.statistics('lineno')
        report = {
            "total_allocated_mb": tracemalloc.get_traced_memory()[0] / 1024 / 1024,
            "top_memory_consumers": [
                {
                    "line": stat.traceback.format()[0],
                    "size_kb": stat.size / 1024
                } for stat in top_stats[:10]
            ]
        }
        return report

    # -----------------------------
    # Performance report
    # -----------------------------
    def get_profile_report(self, name: str) -> Dict[str, Any]:
        """Retorna reporte de profiling en dict"""
        if name not in self.profiles:
            return {"error": f"No hay perfil disponible para: {name}"}

        stats = self.profiles[name]
        output = io.StringIO()
        stats.stream = output
        stats.print_stats(20)
        stats_str = output.getvalue()
        output.close()

        perf_data = self.profile_data.get(name, {})
        report = {
            "name": name,
            "duration_s": perf_data.get("duration", 0),
            "memory_delta_mb": perf_data.get("memory_delta_mb", 0),
            "cpu_percent": perf_data.get("cpu_percent", 0),
            "stats": stats_str,
            "timestamp": perf_data.get("timestamp", time.time())
        }
        return report

    def get_all_profiles_summary(self) -> Dict[str, Any]:
        """Resumen de todos los perfiles"""
        summary = {}
        for name, perf_data in self.profile_data.items():
            summary[name] = {
                "duration_s": perf_data["duration"],
                "memory_delta_mb": perf_data["memory_delta_mb"],
                "cpu_percent": perf_data["cpu_percent"],
                "timestamp": perf_data["timestamp"]
            }
        return summary

    async def profile_async_function(self, func: Callable, *args, **kwargs) -> Dict[str, Any]:
        """Profile una función asíncrona"""
        profiler = cProfile.Profile()
        profiler.enable()

        start_time = time.time()
        start_memory = psutil.Process().memory_info().rss

        try:
            result = await func(*args, **kwargs)
        finally:
            end_time = time.time()
            end_memory = psutil.Process().memory_info().rss
            profiler.disable()

        stats = pstats.Stats(profiler)
        stats.sort_stats('cumulative')

        output = io.StringIO()
        stats.stream = output
        stats.print_stats(10)
        stats_str = output.getvalue()
        output.close()

        return {
            "result": result,
            "duration_s": end_time - start_time,
            "memory_delta_mb": (end_memory - start_memory) / 1024 / 1024,
            "cpu_percent": psutil.cpu_percent(),
            "profile_stats": stats_str,
            "timestamp": time.time()
        }

# ===============================================
# DECORADORES
# ===============================================
def profile_function(name: Optional[str] = None):
    """Decorador para funciones síncronas"""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            profile_name = name or f"{func.__module__}.{func.__name__}"
            with performance_profiler.profile_context(profile_name):
                return func(*args, **kwargs)
        return wrapper
    return decorator

def profile_async_function(name: Optional[str] = None):
    """Decorador para funciones asíncronas"""
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            profile_name = name or f"{func.__module__}.{func.__name__}"
            result_data = await performance_profiler.profile_async_function(func, *args, **kwargs)
            # Guardamos el resultado en profile_data también
            performance_profiler.profile_data[profile_name] = {
                "duration": result_data["duration_s"],
                "memory_delta_mb": result_data["memory_delta_mb"],
                "cpu_percent": result_data["cpu_percent"],
                "timestamp": result_data["timestamp"]
            }
            return result_data["result"]
        return wrapper
    return decorator

# ===============================================
# MIDDLEWARE
# ===============================================
class ProfilingMiddleware:
    """Middleware FastAPI para profiling tipo B"""

    def __init__(self, app, profile_threshold: float = 0.1):
        self.app = app
        self.profile_threshold = profile_threshold
        self.request_count = 0

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        from fastapi import Request
        request = Request(scope, receive)

        start_time = time.time()
        should_profile = (
            self.request_count % 100 == 0 or
            request.url.path in ["/dashboard", "/metrics"]
        )

        response = None
        if should_profile:
            profile_name = f"request_{self.request_count}_{request.method}_{request.url.path.replace('/', '_')}"
            with performance_profiler.profile_context(profile_name):
                response = await self.app(scope, receive, send)
            duration = time.time() - start_time
            if duration > self.profile_threshold:
                performance_profiler.profile_data[profile_name]["duration_s"] = duration
        else:
            response = await self.app(scope, receive, send)

        self.request_count += 1
        return response

# ===============================================
# PERFORMANCE DEL SISTEMA
# ===============================================
def analyze_system_performance() -> Dict[str, Any]:
    process = psutil.Process()
    return {
        "cpu": {
            "percent": psutil.cpu_percent(interval=1),
            "count": psutil.cpu_count(),
            "freq_current": psutil.cpu_freq().current if psutil.cpu_freq() else None
        },
        "memory": {
            "total_mb": psutil.virtual_memory().total / 1024 / 1024,
            "available_mb": psutil.virtual_memory().available / 1024 / 1024,
            "percent": psutil.virtual_memory().percent,
            "process_mb": process.memory_info().rss / 1024 / 1024
        },
        "disk": {
            "total_gb": psutil.disk_usage('/').total / 1024 / 1024 / 1024,
            "free_gb": psutil.disk_usage('/').free / 1024 / 1024 / 1024,
            "percent": psutil.disk_usage('/').percent
        },
        "network": {
            "bytes_sent": psutil.net_io_counters().bytes_sent,
            "bytes_recv": psutil.net_io_counters().bytes_recv
        },
        "process": {
            "pid": process.pid,
            "cpu_percent": process.cpu_percent(),
            "num_threads": process.num_threads(),
            "num_fds": len(process.open_files()) if hasattr(process, 'open_files') else None
        },
        "system": {
            "boot_time": psutil.boot_time(),
            "uptime_seconds": time.time() - psutil.boot_time()
        },
        "timestamp": time.time()
    }

# ===============================================
# INSTANCIA GLOBAL
# ===============================================
performance_profiler = PerformanceProfiler()
