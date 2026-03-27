"""Rotas administrativas — sync manual e operações internas."""

from typing import Any

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.core.database import get_db
from backend.core.deps import get_current_user
from backend.services.sync_service import sync_issues_to_db

router = APIRouter(prefix="/api/admin", tags=["admin"])


@router.post("/sync")
async def trigger_sync(
    _user: dict[str, Any] = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Dispara a sincronização bulk das issues ativas do Jira.

    Requer JWT válido no header Authorization.
    """
    result = await sync_issues_to_db(db)
    return {"message": "Sync concluído.", **result}
