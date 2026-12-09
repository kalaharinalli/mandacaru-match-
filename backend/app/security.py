from datetime import datetime, timedelta, timezone

import bcrypt
import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from . import models
from .config import JWT_ALG, JWT_EXPIRE_MIN, JWT_SECRET
from .database import get_db

oauth2 = OAuth2PasswordBearer(tokenUrl="/auth/login")


def hash_senha(senha: str) -> str:
    # bcrypt com salt aleatório: a senha nunca é salva em texto puro
    return bcrypt.hashpw(senha.encode(), bcrypt.gensalt()).decode()


def confere_senha(senha: str, hashed: str) -> bool:
    return bcrypt.checkpw(senha.encode(), hashed.encode())


def cria_token(user_id: int, role: str) -> str:
    exp = datetime.now(timezone.utc) + timedelta(minutes=JWT_EXPIRE_MIN)
    return jwt.encode({"sub": str(user_id), "role": role, "exp": exp}, JWT_SECRET, algorithm=JWT_ALG)


def usuario_atual(token: str = Depends(oauth2), db: Session = Depends(get_db)) -> models.User:
    erro = HTTPException(status.HTTP_401_UNAUTHORIZED, "Token inválido ou expirado",
                         headers={"WWW-Authenticate": "Bearer"})
    try:
        dados = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALG])
        user = db.get(models.User, int(dados["sub"]))
    except (jwt.PyJWTError, KeyError, ValueError):
        raise erro
    if not user:
        raise erro
    return user


def exige_papel(*papeis: str):
    """RBAC: libera a rota apenas para os papéis informados."""
    def dep(user: models.User = Depends(usuario_atual)) -> models.User:
        if user.role not in papeis:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "Seu perfil não tem permissão para esta ação")
        return user
    return dep


def audita(db: Session, user_id: int | None, acao: str, detalhe: str = "") -> None:
    db.add(models.AuditLog(user_id=user_id, acao=acao, detalhe=detalhe))
