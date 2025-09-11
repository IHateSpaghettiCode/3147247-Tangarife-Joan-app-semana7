#!/usr/bin/env python3
"""
Reporte de cobertura y calidad para dominio Laboratorio (lab_).
"""

import subprocess
import json
from pathlib import Path
from datetime import datetime

class ReporteCalidadLab:
    def __init__(self):
        self.dominio = "lab"
        self.funciones_criticas = [
            "validar_codigo_unico",
            "validar_urgencia_observaciones",
            "crear_muestra",
            "obtener_muestra_por_id"
        ]

    def ejecutar_tests(self):
        print("Ejecutando tests con coverage...")
        result = subprocess.run(
            ["coverage", "run", "-m", "pytest", f"tests/test_{self.dominio}*.py", "-v", "--tb=short"],
            capture_output=True, text=True
        )
        print(result.stdout)
        return result.returncode == 0

    def generar_reportes(self):
        print("Generando reportes coverage...")
        subprocess.run(["coverage", "html", "-d", f"reports/{self.dominio}_html"])
        subprocess.run(["coverage", "json", "-o", f"reports/coverage_{self.dominio}.json"])

    def analizar_cobertura(self):
        with open(f"reports/coverage_{self.dominio}.json", "r") as f:
            data = json.load(f)
        cobertura_total = data.get("totals", {}).get("percent_covered", 0)
        print(f"Cobertura total: {cobertura_total:.2f}%")

        # Aquí podrías agregar análisis más detallados por función crítica
        # Por simplicidad, asumimos que si cobertura > 80% está OK
        cumple = cobertura_total >= 80
        print(f"¿Cumple cobertura mínima 80%? {'Sí' if cumple else 'No'}")
        return cumple

    def generar_recomendaciones(self):
        # Ejemplo simple de recomendaciones
        recomendaciones = [
            "Asegurar validación estricta de código de muestra único.",
            "Agregar tests para casos urgentes sin observaciones.",
            "Mejorar cobertura en endpoints de listado y detalle."
        ]
        print("\nRecomendaciones específicas para Laboratorio:")
        for rec in recomendaciones:
            print(f"- {rec}")

    def generar_reporte_html(self):
        Path("reports/lab").mkdir(parents=True, exist_ok=True)
        contenido = f"""
        <html>
        <head><title>Reporte de Calidad - Laboratorio</title></head>
        <body>
            <h1>Reporte de Calidad - Laboratorio</h1>
            <p>Fecha: {datetime.now().isoformat()}</p>
            <p>Cobertura mínima requerida: 80%</p>
            <p>Funciones críticas: {', '.join(self.funciones_criticas)}</p>
            <h2>Recomendaciones</h2>
            <ul>
                <li>Asegurar validación estricta de código de muestra único.</li>
                <li>Agregar tests para casos urgentes sin observaciones.</li>
                <li>Mejorar cobertura en endpoints de listado y detalle.</li>
            </ul>
        </body>
        </html>
        """
        with open("reports/lab/calidad_report.html", "w") as f:
            f.write(contenido)
        print("Reporte HTML generado en reports/lab/calidad_report.html")

if __name__ == "__main__":
    reporte = ReporteCalidadLab()
    if reporte.ejecutar_tests():
        reporte.generar_reportes()
        if reporte.analizar_cobertura():
            reporte.generar_recomendaciones()
            reporte.generar_reporte_html()
        else:
            print("Cobertura insuficiente, mejorar tests.")
    else:
        print("Error ejecutando tests.")
