from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db
from ..security import audita, exige_papel, usuario_atual

router = APIRouter(prefix="/perfil", tags=["Perfil e LGPD"])


@router.get("")
def ver_perfil(user: models.User = Depends(usuario_atual)):
    if user.startup:
        s = user.startup
        return {"tipo": "startup", **schemas.StartupIn.model_validate(s, from_attributes=True).model_dump()}
    if user.apoiador:
        return {"tipo": user.role, **schemas.ApoiadorIn.model_validate(user.apoiador, from_attributes=True).model_dump()}
    return {"tipo": user.role, "vazio": True}


@router.put("/startup")
def salvar_startup(dados: schemas.StartupIn, user: models.User = Depends(exige_papel("startup")),
                   db: Session = Depends(get_db)):
    s = user.startup or models.Startup(user_id=user.id)
    for k, v in dados.model_dump().items():
        setattr(s, k, v)
    db.add(s)
    audita(db, user.id, "perfil_startup_salvo")
    db.commit()
    return {"ok": True, "id": s.id}


@router.put("/apoiador")
def salvar_apoiador(dados: schemas.ApoiadorIn, user: models.User = Depends(exige_papel("investidor", "mentor")),
                    db: Session = Depends(get_db)):
    if user.role == "investidor" and dados.ticket_max < dados.ticket_min:
        raise HTTPException(422, "O ticket máximo deve ser maior ou igual ao mínimo")
    a = user.apoiador or models.Apoiador(user_id=user.id)
    for k, v in dados.model_dump().items():
        setattr(a, k, v)
    if user.role == "mentor":
        a.ticket_min = a.ticket_max = 0
    db.add(a)
    audita(db, user.id, "perfil_apoiador_salvo")
    db.commit()
    return {"ok": True, "id": a.id}


@router.get("/exportar")
def exportar_dados(user: models.User = Depends(usuario_atual), db: Session = Depends(get_db)):
    """LGPD art. 18: direito de acesso e portabilidade dos dados."""
    audita(db, user.id, "exportacao_dados")
    db.commit()
    return {"conta": {"email": user.email, "nome": user.nome, "papel": user.role,
                      "consentimento_lgpd_em": user.consentimento_lgpd_em, "criado_em": user.criado_em},
            "perfil": ver_perfil(user)}


@router.delete("", status_code=204)
def excluir_conta(user: models.User = Depends(usuario_atual), db: Session = Depends(get_db)):
    """LGPD art. 18: eliminação dos dados pessoais. Remove conta, perfil e conexões."""
    if user.startup:
        db.query(models.Conexao).filter(models.Conexao.startup_id == user.startup.id).delete()
    if user.apoiador:
        db.query(models.Conexao).filter(models.Conexao.apoiador_id == user.apoiador.id).delete()
    audita(db, None, "conta_excluida", f"user_id={user.id}")
    db.delete(user)
    db.commit()
