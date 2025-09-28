"""
API Optimizada Genérica - Tipo B (Academia Musical Armonía)
FICHA 3147247 - Semana 7: Optimización y Performance

FastAPI application with Redis caching, database optimization,
rate limiting middleware, and monitoring/profiling.
"""

from fastapi import FastAPI, Request, Response, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import PlainTextResponse
import time
import asyncio
from contextlib import asynccontextmanager

# Database imports
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
import aiosqlite

# Cache y middleware
from app.cache.redis_config import redis_manager
from app.middleware.cache_middleware import CacheMiddleware
from app.middleware.tipo_b_rate_limiter import TipoBRateLimitMiddleware
from app.middleware.performance_logger import PerformanceLoggingMiddleware

# Monitoring y dashboard
from app.monitoring.metrics_collector import metrics_collector, MetricsMiddleware
from app.monitoring.alerts import alert_manager
from app.monitoring.dashboard import dashboard_router
# from app.routers.optimized_routes import router as optimized_router

# Lifespan event handler
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Handle application startup and shutdown events"""
    # Startup
    print("🚀 Starting API Optimizada Genérica - Tipo B")

    # Initialize Redis (optional - will work without it)
    try:
        await redis_manager.connect()
        print("✅ Redis connected successfully")
    except Exception as e:
        print(f"⚠️  Redis not available: {e}")
        print("ℹ️  Application will run with limited caching capabilities")

    # Start alert monitoring
    asyncio.create_task(alert_manager.start_monitoring())

    # Initialize dashboard data
    from app.monitoring.dashboard import initialize_dashboard_data
    await initialize_dashboard_data()

    yield

    # Shutdown
    print("🛑 Shutting down API Optimizada Genérica")

    # Close Redis connection (if available)
    try:
        await redis_manager.disconnect()
    except:
        pass

# Create FastAPI app
app = FastAPI(
    title="API Optimizada Genérica - Tipo B",
    description="API optimizada para Academia Musical Armonía con Redis caching, optimización de DB, rate limiting y monitoreo",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add cache middleware
app.add_middleware(CacheMiddleware, cache_enabled=True)

# Add rate limiting middleware
app.add_middleware(TipoBRateLimitMiddleware)

# Add performance logging middleware
app.add_middleware(PerformanceLoggingMiddleware, log_level="INFO")

# Add metrics middleware
app.add_middleware(MetricsMiddleware, metrics_collector=metrics_collector)

# Include dashboard router
app.include_router(dashboard_router, prefix="/api", tags=["dashboard"])

# Include routers (will be uncommented as implemented)
# app.include_router(optimized_router, prefix="/api/v1", tags=["optimized"])

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "API Optimizada Genérica - Tipo B (Academia Musical Armonía)",
        "version": "1.0.0",
        "tipo": "B - Servicios Académicos",
        "entidad_principal": "Estudiante",
        "practicas_implementadas": [
            "Redis Caching ✅",
            "Optimización de Base de Datos",
            "Middleware Rate Limiting",
            "Monitoring y Profiling"
        ]
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    redis_status = "connected" if redis_manager.redis else "disconnected"
    return {
        "status": "healthy",
        "timestamp": time.time(),
        "tipo": "B",
        "servicio": "Academia Musical Armonía",
        "redis_status": redis_status
    }

# Metrics endpoint
@app.get("/metrics")
async def metrics():
    """Prometheus metrics endpoint"""
    return PlainTextResponse(
        content=metrics_collector.get_metrics(),
        media_type="text/plain; version=0.0.4; charset=utf-8"
    )

# Dashboard endpoint (redirect to full dashboard)
@app.get("/dashboard")
async def dashboard_redirect():
    """Redirect to full dashboard"""
    from fastapi.responses import RedirectResponse
    return RedirectResponse(url="/api/dashboard/")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )

db_items = []
current_id = 1

from fastapi import HTTPException
from pydantic import BaseModel

class ItemTipoB(BaseModel):
    codigo_item: str
    tipo_analisis: str
    fecha_toma: str
    paciente_id: str
    urgente: bool = False
    observaciones: str = ""

@app.post("/items/", status_code=201)
async def create_item(item: ItemTipoB):
    global current_id
    if not item.codigo_item:
        raise HTTPException(status_code=422, detail="codigo_item vacío")
    if item.urgente and not item.observaciones:
        raise HTTPException(status_code=422, detail="observaciones requeridas para urgente")
    for existing in db_items:
        if existing["codigo_item"] == item.codigo_item:
            raise HTTPException(status_code=400, detail="codigo_item ya existe")
    item_dict = item.dict()
    item_dict["id"] = current_id
    current_id += 1
    db_items.append(item_dict)
    return item_dict

@app.get("/items/")
async def list_items():
    return db_items

@app.get("/items/{item_id}")
async def get_item(item_id: int):
    for item in db_items:
        if item["id"] == item_id:
            return item
    raise HTTPException(status_code=404, detail="Item no encontrado")