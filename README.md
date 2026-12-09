# Mandacaru Match

Plataforma SaaS de **matchmaking entre startups do Porto Digital, mentores e investidores-anjo do Nordeste**.
Projeto Integrador do 5º período de ADS (Faculdade Senac Recife), com o tema "Startups e Economia Criativa".

Autora: Renatha Alves de Lima

---

## O que o MVP faz

| Funcionalidade | Descrição |
|---|---|
| Cadastro e login | Contas para **startup**, **investidor-anjo** e **mentor**, com JWT e aceite da LGPD obrigatório |
| Perfil | A startup informa setor, estágio, ticket buscado, cidade, tags e dados financeiros. O investidor ou mentor informa setores, estágios, faixa de ticket e tags |
| Matching | Score de compatibilidade de 0 a 100 com os motivos do match ("atua em Fintech", "mesma cidade"…) |
| Conexões | Solicitar, aceitar ou recusar. Só quem **recebeu** a solicitação pode responder |
| Painel | Números agregados do ecossistema: startups por setor e conexões por status |
| LGPD | Exportar os próprios dados, excluir a conta e trilha de auditoria (log) |

### Algoritmo de compatibilidade (`backend/app/matching.py`)

| Critério | Pontos |
|---|---|
| Setor da startup está entre os setores do apoiador | 40 |
| Estágio da startup está entre os estágios apoiados | 25 |
| Ticket dentro da faixa (ou próximo: 7 pts). Mentores recebem 15 | 15 |
| Tags em comum (5 por tag) | até 10 |
| Mesma cidade (ou ambos no Nordeste: 6 pts) | 10 |

## Arquitetura

```
frontend (React + TypeScript + Vite)  →  /api  →  backend (FastAPI)  →  PostgreSQL
            nginx em produção                       JWT + RBAC              SQLite nos testes
```

- **Front-end:** React 18, TypeScript, Vite, CSS próprio com as cores da bandeira de Pernambuco (azul #1C4E9D, amarelo do sol #FFD24A, vermelho da estrela #D3242B)
- **Back-end:** Python 3.12, FastAPI, SQLAlchemy 2, Pydantic 2, PyJWT, bcrypt
- **Banco de dados:** PostgreSQL 16 (Docker). Testes usam SQLite
- **Infra:** Docker Compose e GitHub Actions (CI rodando testes e build)

### Estrutura

```
backend/
  app/
    main.py          # cria a API e registra as rotas
    models.py        # tabelas: users, startups, apoiadores, conexoes, audit_log
    schemas.py       # validação de entrada e saída (Pydantic)
    security.py      # hash de senha, JWT, RBAC (exige_papel) e auditoria
    matching.py      # algoritmo de compatibilidade
    seed.py          # dados fictícios de demonstração
    routers/         # auth, perfil, matches, conexoes, painel
  tests/test_api.py  # testes automatizados (pytest)
frontend/
  src/
    api.ts           # cliente HTTP
    App.tsx          # layout e navegação
    pages/           # Auth, Matches, Conexoes, Perfil, Painel
```

## Como rodar

### Opção 1: Docker (mais simples)

```bash
cp .env.example .env        # troque as senhas
docker compose up --build
```

- App: http://localhost:8080
- Documentação da API (Swagger): http://localhost:8000/docs

### Opção 2: Local, sem Docker

**Back-end**

```bash
cd backend
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m app.seed                                  # cria dados de exemplo (SQLite)
uvicorn app.main:app --reload                       # http://localhost:8000/docs
```

**Front-end** (em outro terminal)

```bash
cd frontend
npm install
npm run dev                                         # http://localhost:5173
```

### Usuários de demonstração (fictícios)

Senha de todos: `demo1234`

| E-mail | Papel |
|---|---|
| pagafacil@demo.com | Startup (Fintech) |
| sertaoagro@demo.com | Startup (Agrotech) |
| clinicamais@demo.com | Startup (Healthtech) |
| frevo@demo.com | Startup (Economia Criativa) |
| helena@demo.com | Investidora-anjo |
| marcos@demo.com | Investidor-anjo |
| juliana@demo.com | Investidora-anjo |
| patricia@demo.com | Mentora |
| admin@demo.com | Administração (vê a auditoria em `/admin/auditoria`) |

## Testes (Verificação e Validação)

```bash
cd backend
python -m pytest -q
```

Os testes cobrem:

- o cadastro exige consentimento LGPD;
- a senha é salva com hash bcrypt;
- o login funciona e recusa senha errada;
- o RBAC impede um mentor de criar perfil de startup;
- o fluxo completo funciona: match → solicitação → só quem recebe aceita → dados financeiros só aparecem após a conexão aceita;
- a exportação e a exclusão de conta funcionam (direitos do titular);
- o painel retorna os números agregados.

## Governança de TI e LGPD aplicadas

- **Consentimento explícito** registrado com data e hora no cadastro
- **Senhas com hash bcrypt** (nunca em texto puro)
- **RBAC / menor privilégio:** cada rota checa o papel (`exige_papel`). Dados financeiros da startup só aparecem para quem tem conexão aceita
- **Direitos do titular:** `GET /perfil/exportar` (acesso/portabilidade) e `DELETE /perfil` (eliminação)
- **Trilha de auditoria:** cadastro, login, conexões e exclusões ficam registrados em `audit_log`
- **Segredos fora do código:** `JWT_SECRET` e a senha do banco vêm de variáveis de ambiente (`.env`, que não vai para o Git)
- **Regulação:** a plataforma apenas conecta as partes e não intermedia nem recebe valores investidos (atividade regulada pela CVM)

## Próximos passos

- Upload de pitch deck (S3) com link temporário
- Notificações por e-mail
- Agendamento de mentorias
- Deploy na AWS (ECS ou App Runner + RDS)
- Testes de usabilidade com beta testers do ecossistema (questionário SUS)

> Todos os perfis de demonstração são fictícios.
