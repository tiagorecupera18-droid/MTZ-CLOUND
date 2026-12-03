
import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database import Base, engine
import models

from routes.auth import router as auth_router
from routes.store import router as store_router


# Inicialização da API
app = FastAPI(
    title="MTZX CLOUD",
    description="Plataforma oficial MTZX CLOUD",
    version="1.0.0"
)


# Configuração CORS
origins = os.getenv("FRONTEND_ORIGINS", "*").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in origins],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"]
)


# Registro das rotas
app.include_router(auth_router)
app.include_router(store_router)


# Criação das tabelas do banco
@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)


# Página inicial
@app.get("/")
def home():
    return {
        "name": "MTZX CLOUD",
        "status": "online",
        "message": "API funcionando corretamente",
        "version": "1.0.0"
    }


# Verificação de funcionamento
@app.get("/health")
def health():
    return {
        "status": "online",
        "service": "MTZX CLOUD",
        "api": True
    }


# Informações da plataforma
@app.get("/api/info")
def api_info():
    return {
        "platform": "MTZX CLOUD",
        "version": "1.0.0",
        "modules": [
            "Autenticação",
            "BOT STORE",
            "Banco de dados"
        ]
    }
