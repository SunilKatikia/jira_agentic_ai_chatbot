# Agentic AI Jira Chatbot — Enterprise Requirement File

## Problem Statement
Enterprise delivery teams lose operational efficiency when Jira data is trapped in dashboards, filters, and team-specific workflows. Stakeholders ask natural-language questions, but answers require manual JQL, context switching, and tool-specific expertise. The objective is to build an **agentic chatbot** that can securely read/write Jira context, preserve session memory, and respond in business language.

## Core Functional Silos
1. **Issue Discovery Silo**: Teams rely on manual board navigation and ad hoc filters.
2. **Status Visibility Silo**: Executives cannot query progress quickly across squads.
3. **Knowledge Silo**: Ticket context (dependencies, blockers, history) is not conversational.
4. **Action Silo**: Updating tickets/comments is manual and fragmented.
5. **Security Silo**: Credentials and role-based access are inconsistently implemented.
6. **Automation Silo**: Insights are not integrated into deployment and quality pipelines.

## Real-World Impact of This Fragmentation
- Delayed triage and incident resolution.
- Reduced sprint predictability.
- Higher cognitive load for PMs and engineering leads.
- Lower auditability of operational decisions.
- Increased cost of coordination across programs.

## Summary
The solution is a Flask-based agentic Jira chatbot with guardrailed system instructions, Jira utility tools, session-based ticket context memory, and a modern chat UI. It enables natural-language retrieval and controlled ticket actions while aligning with enterprise security and deployment standards.

## List of 15+ Enterprise Questions (RAG Assistant Use Cases)
1. Which P1 incidents are currently open for platform services?
2. Show all sprint blockers assigned to Team Alpha.
3. Summarize status changes for PROJ-204 in the last 7 days.
4. What tickets are overdue and unassigned?
5. List all stories linked to epic PROJ-1001 and their current status.
6. Which defects escaped to production this quarter?
7. What is the average cycle time for backend bugs this month?
8. Identify tickets with no updates in the last 10 days.
9. Which teams have the highest reopened defect counts?
10. Show all compliance-related tasks still in "To Do".
11. What comments were added to SEC-552 after last release?
12. Which release tickets have unresolved dependencies?
13. Summarize all risks tagged for Q4 delivery.
14. What issues are blocked due to vendor dependencies?
15. Which incidents impacted customers in the EU region?
16. Create a management summary for current sprint health.
17. What tickets mention "data retention" and are still open?

## Project Objective
Build an enterprise-grade, secure, and extensible conversational Jira assistant that:
- Answers operational questions quickly.
- Executes approved actions (search/read/comment).
- Preserves short-term ticket memory per user session.
- Integrates with CI/CD and cloud-native deployment.

## Key Use Cases
- Ticket lookup by key (e.g., `show PROJ-123`).
- JQL-powered issue search in natural workflows.
- Controlled comment posting with audit-friendly confirmations.
- Session-aware conversations referencing previously mentioned tickets.
- Governance-driven responses via system prompt guardrails.

## High-Level Architecture
1. **Frontend**: Responsive web chat UI (`templates/index.html`) with async JavaScript.
2. **Application Layer**: Flask server (`app.py`) with chat endpoint and session context.
3. **Tooling Layer**: Jira API wrappers (`utils.py`) for read/search/comment operations.
4. **Policy Layer**: System instruction guardrails (`prompts.py`).
5. **Secrets Layer**: Environment variables via `.env` (excluded from Git).
6. **Delivery Layer**: GitHub Actions CI/CD + Azure App hosting.

## Tech Stack Overview
- Python 3.11+
- Flask (web application)
- Requests (Jira API communication)
- python-dotenv (local secret loading)
- HTML/CSS/Vanilla JS (chat UI)
- GitHub Actions (CI/CD)
- Azure App Service + Key Vault + Monitor (deployment and operations)

## Document Types for RAG Used
- Jira issue descriptions
- Jira comments and work logs
- Epics and linked dependency metadata
- Incident postmortems (PDF/Markdown)
- Runbooks and SOPs
- Release notes and change requests
- Architecture decisions (ADR documents)
- Security control mappings

## Detailed RAG Flow
1. **User Query Intake** → Normalize request and detect intent.
2. **Policy Validation** → Apply guardrails and authorization checks.
3. **Retriever Stage** → Query Jira API/JQL and knowledge sources.
4. **Context Compression** → Extract top relevant snippets and metadata.
5. **Generator Stage** → Produce concise, action-oriented response.
6. **Tool Execution (Optional)** → Perform allowed Jira action (e.g., comment).
7. **Response + Audit Trail** → Return answer and structured action outcome.

## Security & Privacy Considerations
- Store secrets only in environment variables or secret vaults.
- Never log API tokens or sensitive payloads.
- Enforce least-privilege service credentials.
- Add rate limiting and abuse protection on chat endpoints.
- Apply tenant-level network/IP restrictions for production access.
- Encrypt traffic in transit (TLS) and logs at rest.
- Maintain audit logs for every write action (comment/update).

## Major Challenges & Considerations (Enterprise-Grade Scope)
- Multi-project permission boundaries and role mapping.
- Prompt-injection resistance and tool misuse prevention.
- Data freshness and eventual consistency of Jira indexing.
- Cross-team taxonomy mismatch (labels, components, workflows).
- Scale/performance under concurrent enterprise usage.
- Compliance requirements (SOC2, ISO 27001, GDPR, regional policies).
- Change management and user adoption across functions.

## Deployment Roadmap Using Azure Services
1. **Foundation (Week 1-2)**
   - Provision Azure Resource Group and Virtual Network.
   - Create Azure Container Registry (optional for containerized deployment).
   - Create Azure Key Vault for secrets.
2. **Application Hosting (Week 2-3)**
   - Deploy Flask app to Azure App Service (Linux) or Azure Container Apps.
   - Configure managed identity for secure secret retrieval.
   - Add staging and production slots.
3. **Data + Observability (Week 3)**
   - Enable Application Insights for traces/metrics.
   - Route logs to Azure Monitor + Log Analytics.
   - Build dashboards and alert rules.
4. **Security Hardening (Week 4)**
   - Integrate Microsoft Entra ID authentication.
   - Configure IP restrictions/WAF using Azure Front Door.
   - Enforce HTTPS-only and TLS policy.
5. **Reliability + Scale (Week 5)**
   - Configure autoscale rules and health probes.
   - Add backup/restore strategy and DR documentation.
6. **Operationalization (Week 6)**
   - Implement runbooks, SLOs, incident response playbooks.
   - Complete penetration testing and compliance checks.

## CI/CD Pipeline Setup (Codex → GitHub)
1. Codex generates and commits changes on feature branches.
2. Push branch to GitHub repository.
3. Pull request triggers GitHub Actions pipeline:
   - lint (`ruff`)
   - tests (`pytest` / smoke checks)
   - build artifact
4. On merge to `main`, CD job deploys to Azure App Service using publish profile or OIDC federated credentials.
5. Post-deployment smoke test validates `/` and `/chat` endpoints.
6. Deployment status is surfaced in GitHub checks and Azure Monitor alerts.

## Final Notes
This requirement file defines the baseline for a secure and scalable Jira conversational assistant. The next maturity steps are: full LLM orchestration, enterprise SSO, policy engine integration, and long-term conversation memory with governed storage.
