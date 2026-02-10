"""Flask application entrypoint for the Agentic AI Jira chatbot."""

from __future__ import annotations

import os
import re
from typing import Any

from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request, session
import logging

from prompts import SYSTEM_INSTRUCTION
from utils import (
    JiraClientError,
    add_comment,
    deterministic_chat_fallback,
    format_issue_brief,
    get_issue,
    load_jira_config,
    search_issues,
)

load_dotenv()

logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO"),
    format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
)
LOGGER = logging.getLogger(__name__)

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "dev-only-secret-change-me")

ISSUE_KEY_PATTERN = re.compile(r"\b[A-Z][A-Z0-9]+-\d+\b")
MAX_MESSAGE_LENGTH = int(os.getenv("MAX_MESSAGE_LENGTH", "4000"))


def _extract_ticket_keys(text: str) -> list[str]:
    try:
        keys = ISSUE_KEY_PATTERN.findall(text.upper())
        return sorted(set(keys))
    except Exception:
        return []


def _safe_message(payload: dict[str, Any]) -> str:
    message = str(payload.get("message", "")).strip()
    if len(message) > MAX_MESSAGE_LENGTH:
        raise JiraClientError(
            f"Message too long. Please keep requests under {MAX_MESSAGE_LENGTH} characters."
        )
    return message


def _extract_comment_text(message: str, issue_key: str) -> str:
    try:
        match = re.search(rf"\b{re.escape(issue_key)}\b", message, flags=re.IGNORECASE)
        if not match:
            return ""
        trailing = message[match.end() :]
        return trailing.strip(" :")
    except Exception:
        return ""


def _ensure_session_defaults() -> None:
    if "ticket_keys" not in session:
        session["ticket_keys"] = []


def _handle_jira_intent(user_message: str) -> dict[str, Any] | None:
    msg = user_message.strip()
    lowered = msg.lower()

    if lowered.startswith("show ") or lowered.startswith("get "):
        keys = _extract_ticket_keys(msg)
        if not keys:
            return {"reply": "Please provide a valid Jira issue key like PROJ-123."}
        config = load_jira_config()
        issue = get_issue(config, keys[0])
        brief = format_issue_brief(issue)
        return {
            "reply": (
                f"Issue {brief['key']}: {brief['summary']}\n"
                f"Status: {brief['status']}\n"
                f"Assignee: {brief['assignee']}"
            ),
            "ticket_keys": [brief["key"]],
        }

    if lowered.startswith("search "):
        query = msg[7:].strip()
        if not query:
            return {"reply": "Please provide a JQL query after 'search'."}
        config = load_jira_config()
        issues = search_issues(config, query)
        if not issues:
            return {"reply": "No issues matched that JQL query."}
        briefs = [format_issue_brief(issue) for issue in issues]
        lines = [f"{b['key']} | {b['status']} | {b['summary']}" for b in briefs]
        return {
            "reply": "Top Jira results:\n" + "\n".join(lines),
            "ticket_keys": [b["key"] for b in briefs],
        }

    if lowered.startswith("comment on "):
        keys = _extract_ticket_keys(msg)
        if not keys:
            return {"reply": "Please include a Jira issue key in your comment command."}
        comment_text = _extract_comment_text(msg, keys[0])
        if not comment_text:
            return {"reply": "Please include the comment text after the issue key."}
        config = load_jira_config()
        add_comment(config, keys[0], comment_text)
        return {
            "reply": f"Comment added to {keys[0]}. Action logged for audit traceability.",
            "ticket_keys": [keys[0]],
        }

    return None


@app.route("/", methods=["GET"])
def index() -> str:
    _ensure_session_defaults()
    return render_template("index.html", system_instruction=SYSTEM_INSTRUCTION)


@app.route("/health", methods=["GET"])
def health() -> Any:
    return jsonify({"status": "ok"}), 200


@app.route("/chat", methods=["POST"])
def chat() -> Any:
    _ensure_session_defaults()
    payload = request.get_json(silent=True) or {}
    try:
        user_message = _safe_message(payload)

        if not user_message:
            return jsonify({"error": "Message is required."}), 400

        extracted_keys = _extract_ticket_keys(user_message)
        if extracted_keys:
            session["ticket_keys"] = sorted(set(session["ticket_keys"] + extracted_keys))

        jira_result = _handle_jira_intent(user_message)
        if jira_result is not None:
            added_keys = jira_result.get("ticket_keys", [])
            if added_keys:
                session["ticket_keys"] = sorted(set(session["ticket_keys"] + added_keys))
            return jsonify(
                {
                    "reply": jira_result["reply"],
                    "ticket_keys": session["ticket_keys"],
                }
            )

        fallback = deterministic_chat_fallback(user_message, session["ticket_keys"])
        return jsonify({"reply": fallback, "ticket_keys": session["ticket_keys"]})
    except JiraClientError as exc:
        LOGGER.warning("Handled Jira/client error: %s", exc)
        return jsonify({"error": str(exc), "ticket_keys": session["ticket_keys"]}), 502
    except Exception as exc:  # noqa: BLE001
        LOGGER.exception("Unexpected chat endpoint error")
        return jsonify({"error": f"Unexpected server error: {exc}"}), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")), debug=True)
