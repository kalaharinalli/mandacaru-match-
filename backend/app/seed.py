"""Popula o banco com perfis FICTÍCIOS para demonstração.

Uso:  python -m app.seed
Senha de todos os usuários de exemplo: demo1234
"""
from datetime import datetime, timezone

from sqlalchemy import select

from . import models
from .database import Base, SessionLocal, engine
from .security import hash_senha

STARTUPS = [
    ("pagafacil@demo.com", "PagaFácil NE", "Fintech", "MVP", 300, "Recife",
     "Conciliação de vendas em Pix e cartão para pequenos comércios.", ["pagamentos", "PMEs", "SaaS"],
     ("R$ 18 mil", "R$ 4 mi", "9 meses")),
    ("sertaoagro@demo.com", "SertãoAgro", "Agrotech", "Tração", 800, "Petrolina",
     "Sensores IoT e IA para irrigação na fruticultura.", ["IoT", "IA", "irrigação"], ("R$ 55 mil", "R$ 12 mi", "14 meses")),
    ("clinicamais@demo.com", "Clínica+", "Healthtech", "Ideação", 150, "Olinda",
     "Agendamento e prontuário simplificado para clínicas populares.", ["saúde", "agendamento", "SaaS"], ("—", "R$ 1,2 mi", "5 meses")),
    ("frevo@demo.com", "Frevo Studio", "Economia Criativa", "MVP", 250, "Recife",
     "Marketplace de artistas locais para eventos e audiovisual.", ["marketplace", "cultura", "eventos"], ("R$ 9 mil", "R$ 2,5 mi", "7 meses")),
]
APOIADORES = [
    ("helena@demo.com", "Helena Cavalcanti", "investidor", "Recife", ["Fintech", "Varejo"], ["MVP", "Tração"], 100, 500,
     "Ex-executiva de banco, investe em fintechs B2B.", ["pagamentos", "PMEs"]),
    ("marcos@demo.com", "Marcos Albuquerque", "investidor", "Fortaleza", ["Agrotech", "Energia", "Logística"], ["Tração", "Escala"], 300, 1000,
     "Empresário do agronegócio, foco em tecnologia no campo.", ["IoT", "irrigação"]),
    ("patricia@demo.com", "Patrícia Lins", "mentor", "Recife", ["Healthtech", "Edtech"], ["Ideação", "MVP"], 0, 0,
     "Product manager, mentora de validação e MVP.", ["saúde", "SaaS"]),
    ("juliana@demo.com", "Juliana Barreto", "investidor", "Salvador", ["Economia Criativa", "Edtech"], ["Ideação", "MVP"], 50, 300,
     "Investe em negócios de cultura e impacto no Nordeste.", ["cultura", "marketplace"]),
]


def run():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    if db.scalar(select(models.User).limit(1)):
        print("Banco já possui dados; seed ignorado.")
        return
    agora = datetime.now(timezone.utc)
    senha = hash_senha("demo1234")
    db.add(models.User(email="admin@demo.com", senha_hash=senha, nome="Administração", role="admin",
                       consentimento_lgpd_em=agora))
    for email, nome, setor, est, ticket, cidade, desc, tags, (mrr, val, run_) in STARTUPS:
        u = models.User(email=email, senha_hash=senha, nome=nome, role="startup", consentimento_lgpd_em=agora)
        u.startup = models.Startup(nome=nome, setor=setor, estagio=est, ticket=ticket, cidade=cidade, descricao=desc,
                                   tags=tags, mrr=mrr, valuation=val, runway=run_)
        db.add(u)
    for email, nome, role, cidade, setores, estagios, tmin, tmax, bio, tags in APOIADORES:
        u = models.User(email=email, senha_hash=senha, nome=nome, role=role, consentimento_lgpd_em=agora)
        u.apoiador = models.Apoiador(cidade=cidade, setores=setores, estagios=estagios, ticket_min=tmin,
                                     ticket_max=tmax, bio=bio, tags=tags)
        db.add(u)
    db.commit()
    print("Seed concluído. Usuários de exemplo com senha demo1234.")


if __name__ == "__main__":
    run()
