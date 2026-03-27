"""Modelos SQLAlchemy — tabelas do Supabase PostgreSQL."""

from sqlalchemy import Column, DateTime, Index, Integer, String, func
from sqlalchemy.dialects.postgresql import JSONB

from backend.core.database import Base


class JiraIssue(Base):
    """Chamado do Jira ingerido via Webhook.

    O campo `payload` armazena o JSON bruto do Jira em JSONB,
    garantindo flexibilidade total para queries futuras sem migrações.
    """

    __tablename__ = "jira_issues"

    id = Column(Integer, primary_key=True, autoincrement=True)
    issue_key = Column(String(32), unique=True, nullable=False, index=True)
    account = Column(String(255), nullable=False, index=True)
    project_key = Column(String(32), nullable=False, index=True)
    summary = Column(String(512), nullable=True)
    status = Column(String(64), nullable=True)
    payload = Column(JSONB, nullable=False, default={})
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    __table_args__ = (
        Index("ix_jira_issues_account_project", "account", "project_key"),
    )

    def __repr__(self) -> str:
        return f"<JiraIssue {self.issue_key} [{self.account}]>"
