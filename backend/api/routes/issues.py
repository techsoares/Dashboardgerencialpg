"""Rota de leitura de issues - consulta a tabela jira_issues no Supabase."""

import math
from typing import Any

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.core.database import get_db
from backend.core.deps import get_current_user
from backend.models.base import JiraIssue
from backend.schemas.issues import IssuesPageOut

router = APIRouter(prefix="/api/issues", tags=["issues"])


@router.get("/filters")
async def list_issue_filters(
    _user: dict[str, Any] = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, list[str]]:
    """Retorna as opcoes unicas de conta e projeto disponiveis no banco."""
    accounts = db.execute(
        select(JiraIssue.account)
        .where(JiraIssue.account.is_not(None))
        .distinct()
        .order_by(JiraIssue.account.asc())
    ).scalars().all()

    projects = db.execute(
        select(JiraIssue.project_key)
        .where(JiraIssue.project_key.is_not(None))
        .distinct()
        .order_by(JiraIssue.project_key.asc())
    ).scalars().all()

    return {
        "accounts": [account for account in accounts if account],
        "projects": [project for project in projects if project],
    }


@router.get("", response_model=IssuesPageOut)
async def list_issues(
    project_key: str | None = Query(None, description="Filtrar por chave do projeto (ex: SUP, ENG)"),
    account: str | None = Query(None, description="Filtrar por conta/cliente (ex: Itau)"),
    page: int = Query(1, ge=1, description="Numero da pagina"),
    page_size: int = Query(50, ge=1, le=50, description="Quantidade de itens por pagina"),
    _user: dict[str, Any] = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> IssuesPageOut:
    """Retorna as issues sincronizadas do Jira com paginacao server-side."""
    query = db.query(JiraIssue)

    if project_key:
        query = query.filter(JiraIssue.project_key == project_key.upper())

    if account:
        query = query.filter(JiraIssue.account.ilike(f"%{account}%"))

    total = query.count()
    total_pages = max(math.ceil(total / page_size), 1)
    offset = (page - 1) * page_size

    items = (
        query.order_by(JiraIssue.updated_at.desc())
        .offset(offset)
        .limit(page_size)
        .all()
    )

    return IssuesPageOut(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
        has_next=page < total_pages,
        has_previous=page > 1,
    )
