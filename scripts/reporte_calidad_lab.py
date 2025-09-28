#!/usr/bin/env python3
"""
Reporte de cobertura y calidad - Dominio Laboratorio (tipo B)
FICHA 3147247 - Práctica 26: Monitoring y Profiling

Adaptación Tipo C a Tipo B: resultados retornan dict, integración con pipeline.
"""

import subprocess
import json
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List

class ReporteCalidadLabB:
    def __init__(self):
        self.dominio = "lab"
        self.funciones_criticas: List[str] = [
            "validar_codigo_unico",
            "validar_urgencia_observaciones",
            "crear_muestra",
            "obtener_muestra_por_id"
        ]
        self.cobertura_total: float = 0.0
        self.cumple_minimo: bool = False
        self.recomendaciones: List[str] = [
            "Asegurar validación estricta de código de muestra único.",
            "Agregar tests para casos urgentes sin observaciones.",
            "Mejorar cobertura en endpoints de listado y detalle."
        ]

    # -----------------------------------
    # Ejecución de tests
    # -----------------------------------
    def ejecutar_tests(self) -> Dict[str, Any]:
        result = subprocess.run(
            ["coverage", "run", "-m", "pytest", f"tests/test_{self.dominio}*.py", "-v", "--tb=short"],
            capture_output=True, text=True
        )
        return {
            "success": result.returncode == 0,
            "stdout": result.stdout,
            "stderr": result.stderr
        }

    # -----------------------------------
    # Generación de reportes
    # -----------------------------------
    def generar_reportes(self):
        Path(f"reports/{self.dominio}_html").mkdir(parents=True, exist_ok=True)
        subprocess.run(["coverage", "html", "-d", f"reports/{self.dominio}_html"])
        subprocess.run(["coverage", "json", "-o", f"reports/coverage_{self.dominio}.json"])

    # -----------------------------------
    # Análisis de cobertura
    # -----------------------------------
    def analizar_cobertura(self) -> Dict[str, Any]:
        with open(f"reports/coverage_{self.dominio}.json", "r") as f:
            data = json.load(f)
        self.cobertura_total = data.get("totals", {}).get("percent_covered", 0)
        self.cumple_minimo = self.cobertura_total >= 80
        return {
            "cobertura_total": self.cobertura_total,
            "cumple_minimo": self.cumple_minimo
        }

    # -----------------------------------
    # Recomendaciones
    # -----------------------------------
    def generar_recomendaciones(self) -> Dict[str, Any]:
        return {
            "recomendaciones": self.recomendaciones
        }

    # -----------------------------------
    # Generación de reporte HTML
    # -----------------------------------
    def generar_reporte_html(self) -> str:
        Path(f"reports/{self.dominio}").mkdir(parents=True, exist_ok=True)
        contenido_html = f"""
        <html>
        <head><title>Reporte de Calidad - Laboratorio</title></head>
        <body>
            <h1>Reporte de Calidad - Laboratorio</h1>
            <p>Fecha: {datetime.now().isoformat()}</p>
            <p>Cobertura total: {self.cobertura_total:.2f}%</p>
            <p>Funciones críticas: {', '.join(self.funciones_criticas)}</p>
            <h2>Recomendaciones</h2>
            <ul>
        """
        for rec in self.recomendaciones:
            contenido_html += f"<li>{rec}</li>\n"
        contenido_html += """
            </ul>
        </body>
        </html>
        """
        # Guardar HTML
        path_html = f"reports/{self.dominio}/calidad_report.html"
        with open(path_html, "w") as f:
            f.write(contenido_html)
        return path_html

    # -----------------------------------
    # Resumen tipo B
    # -----------------------------------
    def get_summary(self) -> Dict[str, Any]:
        return {
            "dominio": self.dominio,
            "cobertura_total": self.cobertura_total,
            "cumple_minimo": self.cumple_minimo,
            "funciones_criticas": self.funciones_criticas,
            "recomendaciones": self.recomendaciones,
            "timestamp": datetime.now().isoformat()
        }


# ===============================================
# INSTANCIA GLOBAL TIPO B
# ===============================================
reporte_calidad_lab_b = ReporteCalidadLabB()
