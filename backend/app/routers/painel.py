from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .. import models
from ..database import get_db
from ..security import exige_papel, usuario_atual

router = APIRouter(tags=["Painel"])


@router.get("/painel")
def painel(_: models.User = Depends(usuario_atual), db: Session = Depends(get_db)):
    """Números agregados e anônimos do ecossistema."""
    por_setor = dict(db.execute(select(models.Startup.setor, func.count()).group_by(models.Startup.setor)).all())
    por_status = dict(db.execute(select(models.Conexao.status, func.count()).group_by(models.Conexao.status)).all())
    por_papel = dict(db.execute(select(models.User.role, func.count()).group_by(models.User.role)).all())
    return {
        "startups": por_papel.get("startup", 0),
        "investidores": por_papel.get("investidor", 0),
        "mentores": por_papel.get("mentor", 0),
        "conexoes_por_status": {k: por_status.get(k, 0) for k in models.STATUS},
        "startups_por_setor": por_setor,
    }


@router.get("/admin/auditoria")
def auditoria(_: models.User = Depends(exige_papel("admin")), db: Session = Depends(get_db)):
    logs = db.scalars(select(models.AuditLog).order_by(models.AuditLog.id.desc()).limit(200))
    return [{"id": l.id, "user_id": l.user_id, "acao": l.acao, "detalhe": l.detalhe, "em": l.criado_em} for l in logs]
