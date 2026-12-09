import os

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./mandacaru.db")
JWT_SECRET = os.getenv("JWT_SECRET", "dev-apenas-troque-esta-chave-em-producao-0123456789")
JWT_ALG = "HS256"
JWT_EXPIRE_MIN = int(os.getenv("JWT_EXPIRE_MIN", "120"))
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:5173,http://localhost:8080").split(",")
