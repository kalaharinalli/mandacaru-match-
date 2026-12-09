#!/bin/sh
# Comando de inicialização para o Azure App Service (Linux, Python)
python -m app.seed
python -m uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}
