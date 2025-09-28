# Laboratorio - Testing Semana 6 - FICHA 3147247

## Dominio asignado
- Laboratorio
- Entidad principal: muestra
- Prefijo: lab_

## Resumen de tests implementados
- Tests CRUD para muestras con validaciones específicas
- Validación de código de muestra único
- Validación de observaciones para muestras urgentes
- Tests de autenticación para roles técnicos
- Cobertura > 80% en módulo principal

## Cómo ejecutar tests
```bash
pytest tests/test_lab.py tests/test_lab_auth.py -v

## Requisitos
- Python 3.10+
- FastAPI
- SQLAlchemy
- Pytest
- Redis (opcional, para prácticas Tipo C)

pip install -r requirements.txt

