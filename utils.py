"""Utility layer for Jira + LLM interactions.

This module intentionally isolates external integrations so app.py can stay
focused on request orchestration.
"""

from __future__ import annotations

import logging
import os
from dataclasses import dataclass
from typing import Any

import requests
from requests.auth import HTTPBasicAuth

LOGGER = logging.getLogger(__name__)


class JiraClientError(Exception):
    """Raised when Jira operations fail in an expected way."""


@dataclass
class JiraConfig:
    """Configuration required to call Jira Cloud REST APIs."""

    base_url: str
    email: str
    api_token: str
    timeout_seconds: int = 20


def load_jira_config() -> JiraConfig:
    """Load Jira configuration from environment variables.

    Raises:
        JiraClientError: If required environment variables are missing.
    """

    try:
        base_url = os.environ["JIRA_BASE_URL"].rstrip("/")
        email = os.environ["JIRA_EMAIL"]
        api_token = os.environ["JIRA_API_TOKEN"]
    except KeyError as exc:
        raise JiraClientError(
            "Missing Jira environment variables. Required: JIRA_BASE_URL, "
            "JIRA_EMAIL, JIRA_API_TOKEN"
        ) from exc

    return JiraConfig(base_url=base_url, email=email, api_token=api_token)


def _jira_request(config: JiraConfig, method: str, path: str, **kwargs: Any) -> dict[str, Any]:
    """Run an authenticated Jira API request with robust error handling."""

    url = f"{config.base_url}{path}"
    headers = kwargs.pop("headers", {})
    headers.setdefault("Accept", "application/json")
    headers.setdefault("Content-Type", "application/json")

    try:
        response = requests.request(
            method=method,
            url=url,
            headers=headers,
            timeout=config.timeout_seconds,
            auth=HTTPBasicAuth(config.email, config.api_token),
            **kwargs,
        )
        response.raise_for_status()
    except requests.HTTPError as exc:
        detail = exc.response.text if exc.response is not None else str(exc)
        LOGGER.exception("Jira API HTTP error: %s", detail)
        raise JiraClientError(f"Jira API request failed: {detail}") from exc
    except requests.RequestException as exc:
        LOGGER.exception("Jira API request exception")
        raise JiraClientError(f"Unable to connect to Jira: {exc}") from exc

    try:
        return response.json()
    except ValueError as exc:
        LOGGER.exception("Invalid JSON from Jira")
        raise JiraClientError("Jira returned a non-JSON response") from exc


def get_issue(config: JiraConfig, issue_key: str) -> dict[str, Any]:
    """Fetch a Jira issue by key."""

    return _jira_request(config, "GET", f"/rest/api/3/issue/{issue_key}")


def search_issues(config: JiraConfig, jql: str, max_results: int = 5) -> list[dict[str, Any]]:
    """Search Jira issues by JQL."""

    payload = {
        "jql": jql,
        "maxResults": max_results,
        "fields": ["summary", "status", "assignee", "priority", "created"],
    }
    data = _jira_request(config, "POST", "/rest/api/3/search", json=payload)
    return data.get("issues", [])


def add_comment(config: JiraConfig, issue_key: str, comment: str) -> dict[str, Any]:
    """Add a comment to a Jira ticket."""

    payload = {
        "body": {
            "type": "doc",
            "version": 1,
            "content": [
                {
                    "type": "paragraph",
                    "content": [{"type": "text", "text": comment}],
                }
            ],
        }
    }
    return _jira_request(config, "POST", f"/rest/api/3/issue/{issue_key}/comment", json=payload)


def format_issue_brief(issue: dict[str, Any]) -> dict[str, str]:
    """Return normalized issue fields for LLM/UI consumption."""

    fields = issue.get("fields", {})
    assignee = fields.get("assignee") or {}
    status = fields.get("status") or {}

    return {
        "key": issue.get("key", "UNKNOWN"),
        "summary": fields.get("summary", "No summary"),
        "status": (status.get("name") or "Unknown"),
        "assignee": assignee.get("displayName") or "Unassigned",
    }


def deterministic_chat_fallback(user_message: str, memory_ticket_keys: list[str]) -> str:
    """Fallback responder when no LLM provider is configured.

    This keeps the chatbot functional in offline or credential-less environments.
    """

    try:
        context = (
            f"Known tickets in this session: {', '.join(memory_ticket_keys)}"
            if memory_ticket_keys
            else "No tickets have been referenced in this session yet."
        )
        return (
            "I can help with Jira workflows. "
            f"You said: '{user_message}'. {context}. "
            "Try asking: 'show PRJ-123 details', 'search open bugs in project PRJ', "
            "or 'comment on PRJ-123 ...'."
        )
    except Exception as exc:  # noqa: BLE001
        LOGGER.exception("Fallback response error")
        raise JiraClientError(f"Could not generate fallback response: {exc}") from exc
