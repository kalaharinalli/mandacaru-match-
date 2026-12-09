import os
import tempfile

import pytest

_db = os.path.join(tempfile.mkdtemp(), "teste.db")
os.environ["DATABASE_URL"] = f"sqlite:///{_db}"

from fastapi.testclient import TestClient  # noqa: E402

from app.database import Base, engine  # noqa: E402
from app.main import app  # noqa: E402


@pytest.fixture()
def client():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    with TestClient(app) as c:
        yield c


def cadastra(client, email, role, nome="Teste"):
    r = client.post("/auth/register", json={"email": email, "senha": "senha-forte-1", "nome": nome,
                                            "role": role, "aceite_lgpd": True})
    assert r.status_code == 201, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


STARTUP = {"nome": "PagaFácil NE", "setor": "Fintech", "estagio": "MVP", "ticket": 300, "cidade": "Recife",
           "descricao": "Conciliação de vendas", "tags": ["PMEs", "SaaS"], "mrr": "R$ 18 mil",
           "valuation": "R$ 4 mi", "runway": "9 meses"}
INVESTIDOR = {"cidade": "Recife", "setores": ["Fintech"], "estagios": ["MVP"], "ticket_min": 100, "ticket_max": 500,
              "bio": "Anjo", "tags": ["pmes"]}
