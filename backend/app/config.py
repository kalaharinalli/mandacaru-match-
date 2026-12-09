import os

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./mandacaru.db")
# Render/Heroku entregam "postgres://" ou "postgresql://"; o SQLAlchemy precisa do driver psycopg
for _p in ("postgres://", "postgresql://"):
    if DATABASE_URL.startswith(_p):
        DATABASE_URL = "postgresql+psycopg://" + DATABASE_URL[len(_p):]
JWT_SECRET = os.getenv("JWT_SECRET", "dev-apenas-troque-esta-chave-em-producao-0123456789")
JWT_ALG = "HS256"
JWT_EXPIRE_MIN = int(os.getenv("JWT_EXPIRE_MIN", "120"))
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:5173,http://localhost:8080").split(",")
