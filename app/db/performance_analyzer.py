
"""
Analizador de Performance de Base de Datos para Tipo B - Academia de Música
FICHA 3147247 - Práctica 24: Optimización de Base de Datos

Herramientas para analizar y monitorear performance de consultas SQL.
"""

import time
from typing import Dict, List, Any
from collections import defaultdict
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import event
from app.db.queries_tipo_b import TipoBQueries  # ✅ Cambiado a Tipo B

class DBPerformanceAnalyzer:
    """Analizador de performance de base de datos para Tipo B"""

    def __init__(self):
        self.query_times = defaultdict(list)
        self.slow_queries_threshold = 0.5  # 500ms
        self.slow_queries = []
        self.total_queries = 0
        self.total_time = 0.0

    async def analyze_query_performance(
        self,
        session: AsyncSession,
        query_func,
        *args,
        **kwargs
    ) -> Dict[str, Any]:
        """Analizar performance de una consulta específica"""
        start_time = time.time()

        try:
            result = await query_func(session, *args, **kwargs)
            end_time = time.time()
            duration = end_time - start_time

            # Registrar tiempo de consulta
            query_name = query_func.__name__
            self.query_times[query_name].append(duration)
            self.total_queries += 1
            self.total_time += duration

            # Detectar consultas lentas
            if duration > self.slow_queries_threshold:
                self.slow_queries.append({
                    "query": query_name,
                    "duration": duration,
                    "args": args,
                    "kwargs": kwargs,
                    "timestamp": time.time()
                })

            return {
                "result": result,
                "duration": duration,
                "slow": duration > self.slow_queries_threshold,
                "threshold": self.slow_queries_threshold
            }

        except Exception as e:
            end_time = time.time()
            duration = end_time - start_time
            raise e

    async def get_performance_report(self) -> Dict[str, Any]:
        """Generar reporte de performance"""
        avg_time = self.total_time / self.total_queries if self.total_queries > 0 else 0

        query_stats = {}
        for query_name, times in self.query_times.items():
            query_stats[query_name] = {
                "count": len(times),
                "avg_duration": sum(times) / len(times),
                "max_duration": max(times),
                "min_duration": min(times),
                "total_time": sum(times)
            }

        sorted_queries = sorted(
            query_stats.items(),
            key=lambda x: x[1]["avg_duration"],
            reverse=True
        )

        return {
            "total_queries": self.total_queries,
            "total_time": self.total_time,
            "avg_time_per_query": avg_time,
            "slow_queries_count": len(self.slow_queries),
            "slow_queries_threshold": self.slow_queries_threshold,
            "query_stats": dict(sorted_queries),
            "recent_slow_queries": self.slow_queries[-10:],  # Últimas 10
            "timestamp": time.time()
        }

    def get_slow_queries(self) -> List[Dict]:
        """Obtener consultas lentas"""
        return self.slow_queries

    def clear_stats(self):
        """Limpiar estadísticas"""
        self.query_times.clear()
        self.slow_queries.clear()
        self.total_queries = 0
        self.total_time = 0.0

    async def benchmark_queries_tipo_b(self, session: AsyncSession) -> Dict[str, Any]:
        """Benchmark específico para consultas de Tipo B"""
        results = {}

        # Benchmark get_perfil_usuario
        perfil_result = await self.analyze_query_performance(
            session,
            TipoBQueries.get_perfil_usuario_optimized,
            123  # Usuario de prueba
        )
        results["get_perfil_usuario"] = perfil_result["duration"]

        # Benchmark get_servicios_usuario
        servicios_result = await self.analyze_query_performance(
            session,
            TipoBQueries.get_servicios_usuario_optimized,
            123
        )
        results["get_servicios_usuario"] = servicios_result["duration"]

        # Benchmark get_clases_usuario
        clases_result = await self.analyze_query_performance(
            session,
            TipoBQueries.get_clases_usuario_optimized,
            123,
            limit=10
        )
        results["get_clases_usuario"] = clases_result["duration"]

        # Benchmark estadísticas
        stats_result = await self.analyze_query_performance(
            session,
            TipoBQueries.get_estadisticas_usuario_optimized,
            123,
            dias=30
        )
        results["get_estadisticas_usuario"] = stats_result["duration"]

        # Benchmark dashboard stats
        dashboard_result = await self.analyze_query_performance(
            session,
            TipoBQueries.get_dashboard_stats_optimized
        )
        results["get_dashboard_stats"] = dashboard_result["duration"]

        return {
            "benchmark_results": results,
            "avg_duration": sum(results.values()) / len(results),
            "slow_queries": [k for k, v in results.items() if v > self.slow_queries_threshold]
        }

# Event listener para monitoreo automático de consultas
@event.listens_for(AsyncSession, "before_execute")
def receive_before_execute(conn, clauseelement, multiparams, params, execution_options):
    """Monitorear todas las consultas automáticamente"""
    execution_options['query_start_time'] = time.time()

@event.listens_for(AsyncSession, "after_execute")
def receive_after_execute(conn, clauseelement, multiparams, params, execution_options, result):
    """Registrar tiempo de ejecución de consultas"""
    total = time.time() - execution_options['query_start_time']
    query_text = str(clauseelement)
    if total > 0.1:  # Registrar consultas > 100ms
        print(f"Query took {total:.3f}s: {query_text[:100]}...")

# Instancia global
db_analyzer = DBPerformanceAnalyzer()

