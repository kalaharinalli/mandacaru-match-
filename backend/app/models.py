from datetime import datetime, timezone

from sqlalchemy import JSON, DateTime, Enum, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base

ROLES = ("startup", "investidor", "mentor", "admin")
STATUS = ("pendente", "aceita", "recusada")


def agora() -> datetime:
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(120), unique=True, index=True)
    senha_hash: Mapped[str] = mapped_column(String(120))
    nome: Mapped[str] = mapped_column(String(80))
    role: Mapped[str] = mapped_column(Enum(*ROLES, name="role"))
    consentimento_lgpd_em: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    criado_em: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=agora)

    startup: Mapped["Startup | None"] = relationship(back_populates="user", cascade="all, delete-orphan", uselist=False)
    apoiador: Mapped["Apoiador | None"] = relationship(back_populates="user", cascade="all, delete-orphan", uselist=False)


class Startup(Base):
    __tablename__ = "startups"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), unique=True)
    nome: Mapped[str] = mapped_column(String(80))
    setor: Mapped[str] = mapped_column(String(40))
    estagio: Mapped[str] = mapped_column(String(20))
    ticket: Mapped[int] = mapped_column(Integer, default=0)  # investimento buscado, em R$ mil
    cidade: Mapped[str] = mapped_column(String(60))
    descricao: Mapped[str] = mapped_column(Text, default="")
    tags: Mapped[list] = mapped_column(JSON, default=list)
    # Dados financeiros: CONFIDENCIAIS, só aparecem para quem tem conexão aceita
    mrr: Mapped[str] = mapped_column(String(40), default="")
    valuation: Mapped[str] = mapped_column(String(40), default="")
    runway: Mapped[str] = mapped_column(String(40), default="")

    user: Mapped[User] = relationship(back_populates="startup")


class Apoiador(Base):
    """Investidor-anjo ou mentor."""
    __tablename__ = "apoiadores"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), unique=True)
    cidade: Mapped[str] = mapped_column(String(60))
    setores: Mapped[list] = mapped_column(JSON, default=list)
    estagios: Mapped[list] = mapped_column(JSON, default=list)
    ticket_min: Mapped[int] = mapped_column(Integer, default=0)
    ticket_max: Mapped[int] = mapped_column(Integer, default=0)
    bio: Mapped[str] = mapped_column(Text, default="")
    tags: Mapped[list] = mapped_column(JSON, default=list)

    user: Mapped[User] = relationship(back_populates="apoiador")


class Conexao(Base):
    __tablename__ = "conexoes"
    __table_args__ = (UniqueConstraint("startup_id", "apoiador_id", name="uq_par"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    startup_id: Mapped[int] = mapped_column(ForeignKey("startups.id", ondelete="CASCADE"))
    apoiador_id: Mapped[int] = mapped_column(ForeignKey("apoiadores.id", ondelete="CASCADE"))
    iniciada_por: Mapped[str] = mapped_column(String(10))  # "startup" ou "apoiador"
    status: Mapped[str] = mapped_column(Enum(*STATUS, name="status"), default="pendente")
    mensagem: Mapped[str] = mapped_column(Text, default="")
    criado_em: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=agora)

    startup: Mapped[Startup] = relationship()
    apoiador: Mapped[Apoiador] = relationship()


class AuditLog(Base):
    """Trilha de auditoria (Governança de TI / LGPD)."""
    __tablename__ = "audit_log"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    acao: Mapped[str] = mapped_column(String(60))
    detalhe: Mapped[str] = mapped_column(Text, default="")
    criado_em: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=agora)
