# Agentic AI Jira Chatbot

Enterprise-ready starter project for a Jira-focused conversational assistant.

## What this project includes
- `app.py`: Flask app with session-based ticket key memory and `/chat` API.
- `utils.py`: Jira API tool layer with robust error handling.
- `prompts.py`: Guardrailed system instruction for safe agentic behavior.
- `templates/index.html`: Responsive chat UI with sidebar context panel.
- `docs/PROJECT_REQUIREMENTS.md`: Full enterprise requirement and roadmap document.
- `.github/workflows/ci-cd.yml`: CI/CD pipeline for lint/test/deploy.

## Quickstart
1. Create a virtual environment and install dependencies:
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```
2. Copy env template and set credentials:
   ```bash
   cp .env.example .env
   ```
3. Run the app:
   ```bash
   python app.py
   ```
4. Open `http://localhost:5000`.

## Example commands in chat
- `show PROJ-123`
- `search project = PROJ AND statusCategory != Done`
- `comment on PROJ-123 Investigating root cause now.`

## Security notes
- `.env` is gitignored and must never be committed.
- Use dedicated least-privilege Jira service account credentials.
- Move secrets to Azure Key Vault in production.
