from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import CORS_ORIGINS
from .database import Base, engine
from .routers import auth, conexoes, matches, painel, perfil

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Mandacaru Match API",
    description="Matchmaking entre startups do Porto Digital, mentores e investidores-anjo do Nordeste.",
    version="0.1.0",
)
app.add_middleware(CORSMiddleware, allow_origins=CORS_ORIGINS, allow_credentials=True,
                   allow_methods=["*"], allow_headers=["*"])

for r in (auth.router, perfil.router, matches.router, conexoes.router, painel.router):
    app.include_router(r)


@app.get("/health", tags=["Infra"])
def health():
    return {"status": "ok"}
