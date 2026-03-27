"""Async client for Jira Cloud REST API v3."""

import asyncio
import logging
from base64 import b64encode
from typing import Any

import httpx

from backend.core.config import settings

logger = logging.getLogger(__name__)

DEFAULT_FIELDS = "key,summary,status,project,customfield_10113,customfield_10002"
MAX_RESULTS = 100


class JiraClientError(Exception):
    """Generic JiraClient error."""


class JiraClient:
    """Async wrapper over Jira REST API v3 with Basic Auth."""

    def __init__(self) -> None:
        if not settings.jira_base_url or not settings.jira_email or not settings.jira_token:
            raise JiraClientError("JIRA_BASE_URL, JIRA_EMAIL and JIRA_TOKEN are required.")

        credentials = b64encode(f"{settings.jira_email}:{settings.jira_token}".encode()).decode()
        self._base_url = settings.jira_base_url.rstrip("/")
        self._headers = {
            "Authorization": f"Basic {credentials}",
            "Accept": "application/json",
        }
        self._max_retries = max(settings.jira_max_retries, 0)
        self._base_backoff = max(settings.jira_backoff_seconds, 0.1)
        self._search_url = f"{self._base_url}/rest/api/3/search/jql"

    async def _request_with_retry(
        self,
        client: httpx.AsyncClient,
        method: str,
        url: str,
        *,
        params: dict[str, Any] | None = None,
        json: dict[str, Any] | None = None,
    ) -> httpx.Response:
        for attempt in range(self._max_retries + 1):
            try:
                response = await client.request(
                    method,
                    url,
                    headers=self._headers,
                    params=params,
                    json=json,
                )

                if response.status_code == 429:
                    if attempt >= self._max_retries:
                        response.raise_for_status()
                    retry_after = response.headers.get("Retry-After")
                    wait_seconds = float(retry_after) if retry_after and retry_after.isdigit() else self._base_backoff * (2**attempt)
                    logger.warning("Jira rate limit hit (429). Retrying in %.1fs.", wait_seconds)
                    await asyncio.sleep(wait_seconds)
                    continue

                if 500 <= response.status_code < 600 and attempt < self._max_retries:
                    wait_seconds = self._base_backoff * (2**attempt)
                    logger.warning(
                        "Jira temporary error %s. Retrying in %.1fs.",
                        response.status_code,
                        wait_seconds,
                    )
                    await asyncio.sleep(wait_seconds)
                    continue

                response.raise_for_status()
                return response

            except httpx.TimeoutException as exc:
                if attempt >= self._max_retries:
                    raise JiraClientError(f"Timeout while fetching Jira issues: {exc}")
                wait_seconds = self._base_backoff * (2**attempt)
                logger.warning("Jira timeout. Retrying in %.1fs.", wait_seconds)
                await asyncio.sleep(wait_seconds)
            except httpx.HTTPStatusError as exc:
                raise JiraClientError(
                    f"Jira API returned {exc.response.status_code}: {exc.response.text[:300]}"
                )
            except httpx.HTTPError as exc:
                if attempt >= self._max_retries:
                    raise JiraClientError(f"Network error while contacting Jira: {exc}")
                wait_seconds = self._base_backoff * (2**attempt)
                logger.warning("Jira network error. Retrying in %.1fs.", wait_seconds)
                await asyncio.sleep(wait_seconds)

        raise JiraClientError("Could not fetch Jira issues after retries.")

    async def fetch_active_issues(
        self,
        jql: str = "statusCategory != Done ORDER BY updated DESC",
        fields: str = DEFAULT_FIELDS,
        max_results: int = MAX_RESULTS,
    ) -> list[dict[str, Any]]:
        all_issues: list[dict[str, Any]] = []
        next_page_token: str | None = None

        timeout = httpx.Timeout(timeout=settings.jira_timeout_seconds)
        limits = httpx.Limits(max_connections=20, max_keepalive_connections=10)
        field_list = [field.strip() for field in fields.split(",") if field.strip()]

        async with httpx.AsyncClient(timeout=timeout, limits=limits) as client:
            while True:
                payload: dict[str, Any] = {
                    "jql": jql,
                    "fields": field_list,
                    "maxResults": max_results,
                }
                if next_page_token:
                    payload["nextPageToken"] = next_page_token

                response = await self._request_with_retry(
                    client,
                    "POST",
                    self._search_url,
                    json=payload,
                )

                data = response.json()
                issues = data.get("issues", [])
                all_issues.extend(issues)
                next_page_token = data.get("nextPageToken")
                is_last = data.get("isLast", not next_page_token)

                logger.info(
                    "Jira fetch progress: %d issues fetched so far. is_last=%s",
                    len(all_issues),
                    is_last,
                )

                if is_last or not issues:
                    break

        return all_issues
