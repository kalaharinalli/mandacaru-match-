from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db
from ..matching import calcula_score
from ..security import exige_papel

router = APIRouter(prefix="/matches", tags=["Matching"])


def startup_publica(s: models.Startup, conexao: models.Conexao | None) -> schemas.StartupPublica:
    # Menor privilégio: dados financeiros só com conexão ACEITA
    fin = None
    if conexao and conexao.status == "aceita":
        fin = {"mrr": s.mrr, "valuation": s.valuation, "runway": s.runway}
    return schemas.StartupPublica(id=s.id, nome=s.nome, setor=s.setor, estagio=s.estagio, ticket=s.ticket,
                                  cidade=s.cidade, descricao=s.descricao, tags=s.tags, financeiro=fin)


def apoiador_publico(a: models.Apoiador) -> schemas.ApoiadorPublico:
    return schemas.ApoiadorPublico(id=a.id, nome=a.user.nome, tipo=a.user.role, cidade=a.cidade, setores=a.setores,
                                   estagios=a.estagios, ticket_min=a.ticket_min, ticket_max=a.ticket_max,
                                   bio=a.bio, tags=a.tags)


def _conexao_dict(c: models.Conexao | None):
    return {"id": c.id, "status": c.status, "iniciada_por": c.iniciada_por} if c else None


@router.get("", response_model=list[schemas.MatchOut])
def listar_matches(score_min: int = Query(0, ge=0, le=100), tipo: str | None = None,
                   user: models.User = Depends(exige_papel("startup", "investidor", "mentor")),
                   db: Session = Depends(get_db)):
    resultado: list[schemas.MatchOut] = []
    if user.role == "startup":
        s = user.startup
        if not s:
            raise HTTPException(400, "Complete o perfil da startup para ver seus matches")
        conexoes = {c.apoiador_id: c for c in db.scalars(select(models.Conexao).where(models.Conexao.startup_id == s.id))}
        for a in db.scalars(select(models.Apoiador)):
            if tipo and a.user.role != tipo:
                continue
            pts, motivos = calcula_score(s, a, a.user.role)
            resultado.append(schemas.MatchOut(score=pts, motivos=motivos, perfil=apoiador_publico(a),
                                              conexao=_conexao_dict(conexoes.get(a.id))))
    else:
        a = user.apoiador
        if not a:
            raise HTTPException(400, "Complete seu perfil de mentor/investidor para ver seus matches")
        conexoes = {c.startup_id: c for c in db.scalars(select(models.Conexao).where(models.Conexao.apoiador_id == a.id))}
        for s in db.scalars(select(models.Startup)):
            if tipo and s.setor != tipo:
                continue
            pts, motivos = calcula_score(s, a, user.role)
            c = conexoes.get(s.id)
            resultado.append(schemas.MatchOut(score=pts, motivos=motivos, perfil=startup_publica(s, c),
                                              conexao=_conexao_dict(c)))
    return sorted([r for r in resultado if r.score >= score_min], key=lambda r: r.score, reverse=True)
