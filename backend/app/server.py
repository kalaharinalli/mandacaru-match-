"""Servidor único para produção: site (React compilado) em "/" e API em "/api".

Usado no deploy (Render/Docker raiz). Em desenvolvimento continue usando app.main:app + Vite.
"""
import os

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .main import app as api

STATIC_DIR = os.getenv("STATIC_DIR", os.path.join(os.path.dirname(__file__), "..", "static"))

site = FastAPI(title="Mandacaru Match", docs_url=None, redoc_url=None)
site.mount("/api", api)

if os.path.isdir(STATIC_DIR):
    site.mount("/assets", StaticFiles(directory=os.path.join(STATIC_DIR, "assets")), name="assets")

    @site.get("/{path:path}", include_in_schema=False)
    def spa(path: str):
        arquivo = os.path.join(STATIC_DIR, path)
        if path and os.path.isfile(arquivo):
            return FileResponse(arquivo)
        return FileResponse(os.path.join(STATIC_DIR, "index.html"))
