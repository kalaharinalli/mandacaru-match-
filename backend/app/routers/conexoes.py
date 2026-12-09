from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db
from ..security import audita, exige_papel

router = APIRouter(prefix="/conexoes", tags=["Conexões"])
papeis = exige_papel("startup", "investidor", "mentor")


def _meu_lado(user: models.User):
    if user.role == "startup":
        if not user.startup:
            raise HTTPException(400, "Complete o perfil primeiro")
        return "startup", user.startup.id
    if not user.apoiador:
        raise HTTPException(400, "Complete o perfil primeiro")
    return "apoiador", user.apoiador.id


def _out(c: models.Conexao, lado: str) -> schemas.ConexaoOut:
    return schemas.ConexaoOut(id=c.id, startup=c.startup.nome, apoiador=c.apoiador.user.nome,
                              iniciada_por=c.iniciada_por, status=c.status, mensagem=c.mensagem,
                              criado_em=c.criado_em, recebida=c.iniciada_por != lado)


@router.post("", response_model=schemas.ConexaoOut, status_code=201)
def solicitar(dados: schemas.ConexaoIn, user: models.User = Depends(papeis), db: Session = Depends(get_db)):
    lado, meu_id = _meu_lado(user)
    if lado == "startup":
        if not db.get(models.Apoiador, dados.alvo_id):
            raise HTTPException(404, "Mentor/investidor não encontrado")
        s_id, a_id = meu_id, dados.alvo_id
    else:
        if not db.get(models.Startup, dados.alvo_id):
            raise HTTPException(404, "Startup não encontrada")
        s_id, a_id = dados.alvo_id, meu_id
    if db.scalar(select(models.Conexao).where(models.Conexao.startup_id == s_id, models.Conexao.apoiador_id == a_id)):
        raise HTTPException(409, "Já existe uma conexão entre vocês")
    c = models.Conexao(startup_id=s_id, apoiador_id=a_id, iniciada_por=lado, mensagem=dados.mensagem)
    db.add(c)
    audita(db, user.id, "conexao_solicitada", f"startup={s_id} apoiador={a_id}")
    db.commit()
    db.refresh(c)
    return _out(c, lado)


@router.get("", response_model=list[schemas.ConexaoOut])
def listar(user: models.User = Depends(papeis), db: Session = Depends(get_db)):
    lado, meu_id = _meu_lado(user)
    col = models.Conexao.startup_id if lado == "startup" else models.Conexao.apoiador_id
    q = select(models.Conexao).where(col == meu_id).order_by(models.Conexao.criado_em.desc())
    return [_out(c, lado) for c in db.scalars(q)]


@router.patch("/{conexao_id}", response_model=schemas.ConexaoOut)
def responder(conexao_id: int, dados: schemas.ConexaoUpdate, user: models.User = Depends(papeis),
              db: Session = Depends(get_db)):
    lado, meu_id = _meu_lado(user)
    c = db.get(models.Conexao, conexao_id)
    dono = c and ((lado == "startup" and c.startup_id == meu_id) or (lado == "apoiador" and c.apoiador_id == meu_id))
    if not dono:
        raise HTTPException(404, "Conexão não encontrada")
    if c.iniciada_por == lado:
        raise HTTPException(403, "Só quem recebeu a solicitação pode responder")
    if c.status != "pendente":
        raise HTTPException(409, "Esta conexão já foi respondida")
    c.status = dados.status
    audita(db, user.id, f"conexao_{dados.status}", f"id={c.id}")
    db.commit()
    return _out(c, lado)
