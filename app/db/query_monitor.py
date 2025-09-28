
"""
Monitor de Consultas para Tipo B - Servicios de Usuario (Academia de Música)
FICHA 3147247 - Práctica 24: Optimización de Base de Datos

Monitor en tiempo real de consultas SQL para detectar patrones y optimizaciones.
"""

import asyncio
import time
from typing import Dict, List, Any
from collections import defaultdict, deque
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import event
from app.db.performance_analyzer import db_analyzer

class QueryMonitor:
    """Monitor universal de consultas en tiempo real"""

    def __init__(self, max_history: int = 1000):
        self.max_history = max_history
        self.query_history = deque(maxlen=max_history)
        self.query_patterns = defaultdict(int)
        self.slow_query_threshold = 0.2  # 200ms
        self.monitoring_active = False
        self.stats_interval = 60  # Reporte cada minuto

    async def start_monitoring(self):
        """Iniciar monitoreo de consultas"""
        self.monitoring_active = True
        print("🔍 Iniciando monitor de consultas")

        # Task para reportes periódicos
        asyncio.create_task(self._periodic_stats_report())

    async def stop_monitoring(self):
        """Detener monitoreo"""
        self.monitoring_active = False
        print("⏹️ Monitor de consultas detenido")

    async def _periodic_stats_report(self):
        """Reporte periódico de estadísticas"""
        while self.monitoring_active:
            await asyncio.sleep(self.stats_interval)
            if self.query_history:
                await self._generate_stats_report()

    async def _generate_stats_report(self):
        """Generar y mostrar reporte de estadísticas"""
        query_counts = defaultdict(int)
        total_time = 0.0
        slow_count = 0

        for entry in self.query_history:
            query_type = entry.get("query_type", "unknown")
            query_counts[query_type] += 1
            total_time += entry.get("duration", 0)
            if entry.get("duration", 0) > self.slow_query_threshold:
                slow_count += 1

        avg_time = total_time / len(self.query_history) if self.query_history else 0

        report = {
            "periodo": f"últimos {len(self.query_history)} queries",
            "total_queries": len(self.query_history),
            "avg_duration": avg_time,
            "slow_queries": slow_count,
            "threshold": self.slow_query_threshold,
            "top_queries": dict(sorted(query_counts.items(), key=lambda x: x[1], reverse=True)[:5]),
            "timestamp": time.time()
        }

        print(f"\n📊 REPORTE DE CONSULTAS ({time.strftime('%Y-%m-%d %H:%M:%S')}):")
        print(f"   Total: {report['total_queries']} | Promedio: {report['avg_duration']:.3f}s")
        print(f"   Lentas (> {report['threshold']}s): {report['slow_queries']}")
        print(f"   Top consultas: {dict(list(report['top_queries'].items())[:3])}")

    def log_query(self, query_info: Dict[str, Any]):
        """Registrar consulta en el historial"""
        self.query_history.append(query_info)
        query_type = query_info.get("query_type", "unknown")
        self.query_patterns[query_type] += 1

    async def get_monitor_stats(self) -> Dict[str, Any]:
        """Obtener estadísticas actuales del monitor"""
        query_counts = dict(self.query_patterns)
        total_queries = sum(query_counts.values())
        avg_time = sum(entry.get("duration", 0) for entry in self.query_history) / total_queries if total_queries > 0 else 0

        slow_queries = [q for q in self.query_history if q.get("duration", 0) > self.slow_query_threshold]

        return {
            "total_queries": total_queries,
            "query_patterns": dict(sorted(query_counts.items(), key=lambda x: x[1], reverse=True)),
            "avg_query_time": avg_time,
            "slow_queries_count": len(slow_queries),
            "recent_queries": list(self.query_history)[-20:],  # Últimas 20
            "slow_queries": slow_queries[-10:],  # Últimas 10 lentas
            "history_size": len(self.query_history),
            "monitoring_active": self.monitoring_active
        }

    async def detect_inefficient_patterns(self) -> List[Dict[str, Any]]:
        """Detectar patrones ineficientes en consultas"""
        patterns = []

        # 1. Consultas muy frecuentes sin cache
        frequent_queries = {k: v for k, v in self.query_patterns.items() if v > 100}
        if frequent_queries:
            patterns.append({
                "type": "high_frequency",
                "description": "Consultas muy frecuentes - considerar cache",
                "queries": list(frequent_queries.keys()),
                "count": sum(frequent_queries.values())
            })

        # 2. Consultas lentas recurrentes
        slow_patterns = defaultdict(int)
        for entry in self.query_history:
            if entry.get("duration", 0) > self.slow_query_threshold:
                query_type = entry.get("query_type", "unknown")
                slow_patterns[query_type] += 1

        if slow_patterns:
            patterns.append({
                "type": "recurrent_slow",
                "description": "Consultas lentas recurrentes - optimizar índices",
                "queries": list(slow_patterns.keys()),
                "count": sum(slow_patterns.values())
            })

        # 3. N+1 problem detection
        n1_patterns = self._detect_n1_problem()
        if n1_patterns:
            patterns.append({
                "type": "n1_problem",
                "description": "Posible problema N+1 - usar eager loading",
                "queries": n1_patterns
            })

        return patterns

    def _detect_n1_problem(self) -> List[str]:
        """Detectar posible problema N+1 (simplificado)"""
        n1_queries = []
        for i in range(1, len(self.query_history)):
            prev_query = self.query_history[i-1].get("query_type", "")
            curr_query = self.query_history[i].get("query_type", "")
            if prev_query == curr_query and "usuario" in prev_query:
                n1_queries.append(prev_query)
                break
        return n1_queries

# Event listeners para monitoreo automático
@event.listens_for(AsyncSession, "before_execute")
def receive_before_execute(conn, clauseelement, multiparams, params, execution_options):
    """Registrar inicio de consulta"""
    start_time = time.time()
    execution_options['query_start_time'] = start_time
    execution_options['query_text'] = str(clauseelement)

@event.listens_for(AsyncSession, "after_execute")
def receive_after_execute(conn, clauseelement, multiparams, params, execution_options, result):
    """Registrar fin de consulta y log"""
    end_time = time.time()
    duration = end_time - execution_options['query_start_time']
    query_text = execution_options.get('query_text', '')

    query_type = "unknown"
    if "perfiles_usuarios" in query_text:
        query_type = "perfil_usuario"
    elif "servicios_usuarios" in query_text:
        query_type = "servicio_usuario"
    elif "clases_usuarios" in query_text:
        query_type = "clase_usuario"
    elif "SELECT" in query_text and "COUNT" in query_text:
        query_type = "estadistica"
    elif "INSERT" in query_text or "UPDATE" in query_text:
        query_type = "modificacion"

    global query_monitor
    query_info = {
        "query_type": query_type,
        "duration": duration,
        "full_query": query_text[:200],
        "timestamp": end_time,
        "slow": duration > query_monitor.slow_query_threshold
    }

    query_monitor.log_query(query_info)

    if duration > query_monitor.slow_query_threshold:
        print(f"🐌 CONSULTA LENTA ({duration:.3f}s): {query_type} - {query_text[:100]}...")

# Instancia global del monitor
query_monitor = QueryMonitor()

