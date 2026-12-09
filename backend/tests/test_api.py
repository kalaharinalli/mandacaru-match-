from conftest import INVESTIDOR, STARTUP, cadastra


def test_cadastro_exige_consentimento_lgpd(client):
    r = client.post("/auth/register", json={"email": "a@a.com", "senha": "senha-forte-1", "nome": "A",
                                            "role": "startup", "aceite_lgpd": False})
    assert r.status_code == 422


def test_senha_nao_fica_em_texto_puro(client):
    cadastra(client, "b@b.com", "startup")
    from app.database import SessionLocal
    from app.models import User
    u = SessionLocal().query(User).first()
    assert u.senha_hash != "senha-forte-1" and u.senha_hash.startswith("$2")


def test_login_e_me(client):
    cadastra(client, "c@c.com", "mentor", "Carla")
    r = client.post("/auth/login", data={"username": "c@c.com", "password": "senha-forte-1"})
    assert r.status_code == 200
    me = client.get("/auth/me", headers={"Authorization": f"Bearer {r.json()['access_token']}"}).json()
    assert me["nome"] == "Carla" and me["role"] == "mentor"
    assert client.post("/auth/login", data={"username": "c@c.com", "password": "errada"}).status_code == 401


def test_rbac_mentor_nao_salva_perfil_de_startup(client):
    h = cadastra(client, "d@d.com", "mentor")
    assert client.put("/perfil/startup", json=STARTUP, headers=h).status_code == 403


def test_fluxo_match_conexao_e_dados_financeiros(client):
    hs = cadastra(client, "s@s.com", "startup")
    hi = cadastra(client, "i@i.com", "investidor", "Helena")
    assert client.put("/perfil/startup", json=STARTUP, headers=hs).status_code == 200
    assert client.put("/perfil/apoiador", json=INVESTIDOR, headers=hi).status_code == 200

    # score: setor 40 + estágio 25 + ticket 15 + 1 tag 5 + mesma cidade 10 = 95
    m = client.get("/matches", headers=hs).json()
    assert m[0]["score"] == 95 and m[0]["perfil"]["nome"] == "Helena"

    # investidor vê a startup, mas SEM dados financeiros antes da conexão aceita
    mi = client.get("/matches", headers=hi).json()
    assert mi[0]["perfil"]["financeiro"] is None

    c = client.post("/conexoes", json={"alvo_id": mi[0]["perfil"]["id"], "mensagem": "Oi!"}, headers=hi).json()
    # quem enviou não pode aceitar a própria solicitação
    assert client.patch(f"/conexoes/{c['id']}", json={"status": "aceita"}, headers=hi).status_code == 403
    assert client.patch(f"/conexoes/{c['id']}", json={"status": "aceita"}, headers=hs).status_code == 200

    mi = client.get("/matches", headers=hi).json()
    assert mi[0]["perfil"]["financeiro"]["mrr"] == "R$ 18 mil"
    assert client.post("/conexoes", json={"alvo_id": mi[0]["perfil"]["id"]}, headers=hi).status_code == 409


def test_exportar_e_excluir_conta(client):
    h = cadastra(client, "e@e.com", "startup")
    client.put("/perfil/startup", json=STARTUP, headers=h)
    exp = client.get("/perfil/exportar", headers=h).json()
    assert exp["conta"]["email"] == "e@e.com" and exp["perfil"]["nome"] == "PagaFácil NE"
    assert client.delete("/perfil", headers=h).status_code == 204
    assert client.get("/auth/me", headers=h).status_code == 401


def test_painel(client):
    h = cadastra(client, "f@f.com", "startup")
    client.put("/perfil/startup", json=STARTUP, headers=h)
    p = client.get("/painel", headers=h).json()
    assert p["startups"] == 1 and p["startups_por_setor"] == {"Fintech": 1}
