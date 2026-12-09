from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db
from ..security import audita, confere_senha, cria_token, hash_senha, usuario_atual

router = APIRouter(prefix="/auth", tags=["Autenticação"])


@router.post("/register", response_model=schemas.TokenOut, status_code=201)
def register(dados: schemas.RegisterIn, db: Session = Depends(get_db)):
    email = dados.email.lower()
    if db.scalar(select(models.User).where(models.User.email == email)):
        raise HTTPException(status.HTTP_409_CONFLICT, "E-mail já cadastrado")
    user = models.User(email=email, senha_hash=hash_senha(dados.senha), nome=dados.nome, role=dados.role,
                       consentimento_lgpd_em=datetime.now(timezone.utc))
    db.add(user)
    db.flush()
    audita(db, user.id, "cadastro", f"papel={user.role}; consentimento LGPD registrado")
    db.commit()
    return {"access_token": cria_token(user.id, user.role)}


@router.post("/login", response_model=schemas.TokenOut)
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.scalar(select(models.User).where(models.User.email == form.username.lower()))
    if not user or not confere_senha(form.password, user.senha_hash):
        # mensagem genérica para não revelar se o e-mail existe
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "E-mail ou senha incorretos")
    audita(db, user.id, "login")
    db.commit()
    return {"access_token": cria_token(user.id, user.role)}


@router.get("/me", response_model=schemas.UserOut)
def me(user: models.User = Depends(usuario_atual)):
    return schemas.UserOut(id=user.id, email=user.email, nome=user.nome, role=user.role,
                           tem_perfil=bool(user.startup or user.apoiador))
