from datetime import datetime
from typing import Any

from pydantic import BaseModel


class IssueOut(BaseModel):
    """Schema de saída para issues do Jira."""

    id: int
    issue_key: str
    account: str
    project_key: str
    summary: str | None = None
    status: str | None = None
    payload: dict[str, Any] = {}
    created_at: datetime | None = None
    updated_at: datetime | None = None

    model_config = {"from_attributes": True}


class IssuesPageOut(BaseModel):
    """Resposta paginada para listagem de issues."""

    items: list[IssueOut]
    total: int
    page: int
    page_size: int
    total_pages: int
    has_next: bool
    has_previous: bool
