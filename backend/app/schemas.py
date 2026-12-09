from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, model_validator

SETORES = ["Fintech", "Healthtech", "Edtech", "Agrotech", "Logística", "Varejo", "Energia", "Economia Criativa"]
ESTAGIOS = ["Ideação", "MVP", "Tração", "Escala"]
Setor = Literal["Fintech", "Healthtech", "Edtech", "Agrotech", "Logística", "Varejo", "Energia", "Economia Criativa"]
Estagio = Literal["Ideação", "MVP", "Tração", "Escala"]


class RegisterIn(BaseModel):
    email: EmailStr
    senha: str = Field(min_length=8, max_length=72)
    nome: str = Field(min_length=2, max_length=80)
    role: Literal["startup", "investidor", "mentor"]
    aceite_lgpd: bool

    @model_validator(mode="after")
    def exige_consentimento(self):
        if not self.aceite_lgpd:
            raise ValueError("É necessário aceitar a Política de Privacidade (LGPD) para criar a conta.")
        return self


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    email: EmailStr
    nome: str
    role: str
    tem_perfil: bool = False


class StartupIn(BaseModel):
    nome: str = Field(min_length=2, max_length=80)
    setor: Setor
    estagio: Estagio
    ticket: int = Field(ge=0, le=100_000)
    cidade: str = Field(min_length=2, max_length=60)
    descricao: str = Field(default="", max_length=500)
    tags: list[str] = Field(default_factory=list, max_length=10)
    mrr: str = Field(default="", max_length=40)
    valuation: str = Field(default="", max_length=40)
    runway: str = Field(default="", max_length=40)


class ApoiadorIn(BaseModel):
    cidade: str = Field(min_length=2, max_length=60)
    setores: list[Setor] = Field(min_length=1)
    estagios: list[Estagio] = Field(min_length=1)
    ticket_min: int = Field(default=0, ge=0)
    ticket_max: int = Field(default=0, ge=0)
    bio: str = Field(default="", max_length=500)
    tags: list[str] = Field(default_factory=list, max_length=10)


class StartupPublica(BaseModel):
    id: int
    nome: str
    setor: str
    estagio: str
    ticket: int
    cidade: str
    descricao: str
    tags: list[str]
    financeiro: dict | None = None  # só preenchido com conexão aceita


class ApoiadorPublico(BaseModel):
    id: int
    nome: str
    tipo: str
    cidade: str
    setores: list[str]
    estagios: list[str]
    ticket_min: int
    ticket_max: int
    bio: str
    tags: list[str]


class MatchOut(BaseModel):
    score: int
    motivos: list[str]
    perfil: StartupPublica | ApoiadorPublico
    conexao: dict | None = None


class ConexaoIn(BaseModel):
    alvo_id: int
    mensagem: str = Field(default="", max_length=500)


class ConexaoUpdate(BaseModel):
    status: Literal["aceita", "recusada"]


class ConexaoOut(BaseModel):
    id: int
    startup: str
    apoiador: str
    iniciada_por: str
    status: str
    mensagem: str
    criado_em: datetime
    recebida: bool
