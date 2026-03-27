"""Bulk sync service - upserts Jira issues into Supabase."""

import logging
from typing import Any

from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.orm import Session

from backend.models.base import JiraIssue
from backend.services.jira_client import JiraClient, JiraClientError

logger = logging.getLogger(__name__)


def _extract_account(issue: dict[str, Any]) -> str:
    fields = issue.get("fields", {})
    # Tempo Account is the primary source in this Jira instance. The legacy
    # customfield_10002 fallback is kept to avoid breaking older projects.
    account_field = fields.get("customfield_10113") or fields.get("customfield_10002")

    if account_field is None:
        return "Sem Conta"

    if isinstance(account_field, str):
        return account_field

    if isinstance(account_field, list) and account_field:
        first = account_field[0]
        if isinstance(first, dict):
            return first.get("name") or first.get("value") or "Sem Conta"
        return str(first)

    if isinstance(account_field, dict):
        return account_field.get("name") or account_field.get("value") or "Sem Conta"

    return "Sem Conta"


async def sync_issues_to_db(
    db: Session,
    jql: str = 'statusCategory != Done AND status NOT IN ("Concluido", "Cancelado", "Done", "Closed") ORDER BY updated DESC',
) -> dict[str, int]:
    """Fetch active Jira issues and perform bulk upsert."""
    client = JiraClient()

    try:
        issues = await client.fetch_active_issues(jql=jql)
    except JiraClientError as exc:
        logger.error("Failed to fetch Jira issues: %s", exc)
        raise

    rows: list[dict[str, Any]] = []
    errors = 0

    for issue in issues:
        try:
            fields = issue.get("fields", {})
            issue_key = issue.get("key", "")
            if not issue_key:
                errors += 1
                logger.warning("Skipping Jira issue without key.")
                continue

            rows.append(
                {
                    "issue_key": issue_key,
                    "account": _extract_account(issue),
                    "project_key": fields.get("project", {}).get("key", ""),
                    "summary": fields.get("summary", ""),
                    "status": fields.get("status", {}).get("name", ""),
                    "payload": issue,
                }
            )
        except Exception:
            logger.exception("Error normalizing issue %s", issue.get("key"))
            errors += 1

    if rows:
        stmt = pg_insert(JiraIssue).values(rows)
        stmt = stmt.on_conflict_do_update(
            index_elements=["issue_key"],
            set_={
                "account": stmt.excluded.account,
                "project_key": stmt.excluded.project_key,
                "summary": stmt.excluded.summary,
                "status": stmt.excluded.status,
                "payload": stmt.excluded.payload,
            },
        )
        db.execute(stmt)

    db.commit()
    synced = len(rows)
    logger.info("Sync complete: %d synced, %d errors.", synced, errors)
    return {"synced": synced, "errors": errors}
