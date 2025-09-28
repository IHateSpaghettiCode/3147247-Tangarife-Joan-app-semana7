
"""
Dashboard Web para Monitoring - Tipo B
FICHA 3147247 - Práctica 26: Monitoring y Profiling

Dashboard interactivo para monitoreo en tiempo real de la API optimizada.
"""

import asyncio
import time
from typing import Dict, Any
from fastapi import APIRouter, Request, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates
import os

from app.monitoring.metrics_collector import metrics_collector
from app.monitoring.tipo_b_metrics import tipo_b_metrics
from app.monitoring.alerts import alert_manager
from app.monitoring.profiler import performance_profiler, analyze_system_performance
from app.db.queries_tipo_b import TipoBQueries


# Router para dashboard
router = APIRouter(prefix="/dashboard", tags=["monitoring"])

# Templates
templates_dir = os.path.join(os.path.dirname(__file__), "..", "templates")
templates = Jinja2Templates(directory=templates_dir)

@router.get("/", response_class=HTMLResponse)
async def dashboard_page(request: Request):
    """Página principal del dashboard"""
    return templates.TemplateResponse("dashboard.html", {"request": request})

@router.get("/data", response_class=JSONResponse)
async def dashboard_data():
    """Datos del dashboard en formato JSON"""
    try:
        system_perf = analyze_system_performance()
        tipo_b_summary = tipo_b_metrics.get_tipo_b_metrics_summary()

        active_alerts = alert_manager.get_active_alerts()
        alerts_data = [
            {
                "id": alert.id,
                "type": alert.alert_type.value,
                "severity": alert.severity.value,
                "message": alert.message,
                "timestamp": alert.timestamp
            }
            for alert in active_alerts
        ]

        # Simulación de datos de negocio (Academia de Música)
        dashboard_data = {
            "estudiantes_activos": tipo_b_summary.get("estudiantes_activos", 0),
            "estudiantes_premium": 75,   # Simulado
            "estudiantes_basicos": 120,  # Simulado
            "clases_programadas": tipo_b_summary.get("clases_programadas", 0),
            "clases_por_iniciar": tipo_b_summary.get("clases_por_iniciar", 0),
            "asistencias_hoy": tipo_b_summary.get("asistencias_total", 0),
            "cpu_usage": round(system_perf["cpu"]["percent"], 1),
            "memory_usage": round(system_perf["memory"]["percent"], 1),
            "disk_usage": round(system_perf["disk"]["percent"], 1),
            "cache_hit_ratio": 0.88,  # Simulado
            "pagos_hoy": tipo_b_summary.get("pagos_total", 0),
            "eventos_hoy": tipo_b_summary.get("eventos_hoy", 0),
            "rate_limits": 0,  # Simulado
            "operaciones_perfil": 30,   # Simulado
            "operaciones_clases": 42,   # Simulado
            "operaciones_eventos": 20,  # Simulado
            "alerts": alerts_data,
            "timestamp": time.time()
        }

        return dashboard_data

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error obteniendo datos del dashboard: {str(e)}")

@router.get("/metrics/summary")
async def metrics_summary():
    """Resumen de métricas del sistema"""
    try:
        system_perf = analyze_system_performance()
        tipo_b_summary = tipo_b_metrics.get_tipo_b_metrics_summary()

        return {
            "system": system_perf,
            "tipo_b": tipo_b_summary,
            "metrics_collector": metrics_collector.get_metrics_dict(),
            "timestamp": time.time()
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error obteniendo resumen de métricas: {str(e)}")

@router.get("/alerts")
async def get_alerts(limit: int = 50):
    """Obtener alertas del sistema"""
    try:
        active_alerts = alert_manager.get_active_alerts()
        alert_history = alert_manager.get_alert_history(limit)

        return {
            "active": [
                {
                    "id": alert.id,
                    "rule_name": alert.rule_name,
                    "type": alert.alert_type.value,
                    "severity": alert.severity.value,
                    "message": alert.message,
                    "timestamp": alert.timestamp,
                    "resolved": alert.resolved
                }
                for alert in active_alerts
            ],
            "history": [
                {
                    "id": alert.id,
                    "rule_name": alert.rule_name,
                    "type": alert.alert_type.value,
                    "severity": alert.severity.value,
                    "message": alert.message,
                    "timestamp": alert.timestamp,
                    "resolved": alert.resolved,
                    "resolved_at": alert.resolved_at
                }
                for alert in alert_history
            ],
            "total_active": len(active_alerts),
            "total_history": len(alert_history)
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error obteniendo alertas: {str(e)}")

@router.delete("/alerts/{alert_id}")
async def resolve_alert(alert_id: str):
    """Resolver una alerta manualmente"""
    try:
        alert_manager.resolve_alert(alert_id)
        return {"message": f"Alerta {alert_id} resuelta"}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error resolviendo alerta: {str(e)}")

@router.get("/performance/profile")
async def get_performance_profiles():
    """Obtener perfiles de performance"""
    try:
        profiles_summary = performance_profiler.get_all_profiles_summary()
        return {
            "profiles": profiles_summary,
            "memory_report": performance_profiler.get_memory_report(),
            "total_profiles": len(profiles_summary)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error obteniendo perfiles de performance: {str(e)}")

@router.get("/performance/profile/{name}")
async def get_specific_profile(name: str):
    """Obtener perfil específico de performance"""
    try:
        profile_report = performance_profiler.get_profile_report(name)
        return {
            "name": name,
            "report": profile_report,
            "timestamp": time.time()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error obteniendo perfil {name}: {str(e)}")

@router.post("/performance/memory/start")
async def start_memory_tracking():
    """Iniciar tracking de memoria"""
    try:
        performance_profiler.start_memory_tracking()
        return {"message": "Memory tracking started"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error iniciando memory tracking: {str(e)}")

@router.post("/performance/memory/stop")
async def stop_memory_tracking():
    """Detener tracking de memoria"""
    try:
        performance_profiler.stop_memory_tracking()
        return {"message": "Memory tracking stopped"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deteniendo memory tracking: {str(e)}")

@router.get("/health/detailed")
async def detailed_health_check():
    """Health check detallado con métricas"""
    try:
        system_perf = analyze_system_performance()
        tipo_b_summary = tipo_b_metrics.get_tipo_b_metrics_summary()

        cpu_ok = system_perf["cpu"]["percent"] < 80
        memory_ok = system_perf["memory"]["percent"] < 85
        redis_ok = True  # Simulado

        overall_status = "healthy" if (cpu_ok and memory_ok and redis_ok) else "degraded"

        return {
            "status": overall_status,
            "timestamp": time.time(),
            "version": "1.0.0",
            "tipo": "B",
            "servicio": "Academia de Música",
            "system": {
                "cpu_percent": system_perf["cpu"]["percent"],
                "cpu_ok": cpu_ok,
                "memory_percent": system_perf["memory"]["percent"],
                "memory_ok": memory_ok,
                "disk_percent": system_perf["disk"]["percent"],
                "uptime_seconds": system_perf["system"]["uptime_seconds"]
            },
            "redis": {
                "status": "connected" if redis_ok else "disconnected"
            },
            "tipo_b_metrics": tipo_b_summary,
            "alerts_active": len(alert_manager.get_active_alerts())
        }

    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e),
            "timestamp": time.time()
        }

# Inicialización de datos simulados
async def initialize_dashboard_data():
    """Inicializar datos del dashboard con valores simulados"""
    tipo_b_metrics.estudiantes_activos.set(195)
    tipo_b_metrics.clases_programadas.set(48)
    tipo_b_metrics.clases_por_iniciar.set(6)
    tipo_b_metrics.asistencias_total.inc(30)
    tipo_b_metrics.pagos_total.inc(12)
    tipo_b_metrics.eventos_hoy.inc(5)

    print("🎼 Dashboard data initialized (Tipo B)")

# Instancia del router
dashboard_router = router

