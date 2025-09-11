#app/main.py
from fastapi import FastAPI, HTTPException, status, Depends
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from typing import List, Optional
from pydantic import BaseModel, Field
from datetime import datetime

app = FastAPI()

# --- Muestras ---
class MuestraCreate(BaseModel):
    codigo_muestra: str = Field(..., min_length=1)
    tipo_analisis: str
    fecha_toma: datetime
    paciente_id: str
    urgente: bool
    observaciones: Optional[str] = ""

class Muestra(MuestraCreate):
    id: int

db_muestras: List[Muestra] = []
current_id = 1

# Cambia la función create para usar MuestraCreate como input y devolver Muestra:

@app.post("/muestras/", response_model=Muestra, status_code=status.HTTP_201_CREATED)
async def create_muestra(muestra: MuestraCreate):
    global current_id
    if muestra.urgente and (not muestra.observaciones or muestra.observaciones.strip() == ""):
        raise HTTPException(status_code=422, detail="Observaciones requeridas si es urgente")

    if any(m.codigo_muestra == muestra.codigo_muestra for m in db_muestras):
        raise HTTPException(status_code=400, detail="codigo_muestra debe ser único")

    muestra_nueva = Muestra(id=current_id, **muestra.model_dump())
    current_id += 1
    db_muestras.append(muestra_nueva)
    return muestra_nueva

@app.get("/muestras/", response_model=List[Muestra])
async def listar_muestras():
    return db_muestras

@app.get("/muestras/{muestra_id}", response_model=Muestra)
async def get_muestra(muestra_id: int):
    for muestra in db_muestras:
        if muestra.id == muestra_id:
            return muestra
    raise HTTPException(status_code=404, detail="Muestra no encontrada")


# --- Usuarios y autenticación ---

class Usuario(BaseModel):
    email: str
    password: str  # en un caso real debería estar hasheada
    rol: str  # ej: "tecnico"

db_usuarios = {}

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

def fake_hash_password(password: str):
    return "hashed_" + password

@app.post("/registro-tecnico/", status_code=status.HTTP_201_CREATED)
async def registro_tecnico(usuario: Usuario):
    if usuario.email in db_usuarios:
        raise HTTPException(status_code=400, detail="Usuario ya existe")
    # Guardar usuario (password sin hashear para tests)
    db_usuarios[usuario.email] = usuario
    return {"msg": "Usuario creado"}

@app.post("/token")
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    user = db_usuarios.get(form_data.username)
    if not user or user.password != form_data.password:
        raise HTTPException(status_code=400, detail="Credenciales inválidas")
    # Token ficticio solo para pruebas
    return {"access_token": user.email, "token_type": "bearer"}

def get_current_user(token: str = Depends(oauth2_scheme)):
    user = db_usuarios.get(token)
    if not user:
        raise HTTPException(status_code=401, detail="Token inválido")
    return user

@app.get("/endpoint-protegido")
async def endpoint_protegido(user: Usuario = Depends(get_current_user)):
    return {"msg": f"Hola, {user.email} - Acceso autorizado"}
