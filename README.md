# RevenuePulse AI – Intelligent Sales Automation System

RevenuePulse AI is a production-grade portfolio project that models a realistic B2B SaaS sales automation platform. It combines lead ingestion, scoring, pipeline automation, message recommendations, and revenue analytics into a cohesive full-stack system designed to look and feel like a real internal product used by a go-to-market team.

The repository is intentionally engineered for recruiter and client review. It emphasizes code quality, architecture clarity, extensibility, infrastructure realism, and a strong product presentation.

## Business Overview

Modern revenue teams struggle with fragmented lead sources, inconsistent follow-up, and weak attribution across channels. RevenuePulse AI solves this by centralizing lead intake, enriching each lead with behavioral and heuristic intelligence, automating follow-up decisions, and surfacing analytics that connect campaigns to pipeline and revenue.

### Core value propositions

- Ingest leads from webhooks, channel adapters, and CSV/CRM imports.
- Score and prioritize leads using engagement, recency, intent, value, and historical performance.
- Trigger automation rules for follow-up, alerting, and event logging.
- Recommend channel-specific outreach messages with optional LLM refinement.
- Track revenue attribution by source and campaign.
- Provide a SaaS-style dashboard for operators, SDRs, lifecycle marketers, and revenue leaders.

## Why this stack

### Backend

- **FastAPI** for a clean, modern Python API with strong typing and automatic docs.
- **Python 3.11+** for performance, typing, and ecosystem maturity.
- **SQLAlchemy 2.0** for explicit, scalable ORM/data access patterns.
- **PostgreSQL** as the primary relational store.
- **Alembic** for migration discipline.
- **Celery + Redis** for scheduled automation and asynchronous jobs.
- **Pandas / NumPy** for analytics and scoring calculations.
- **httpx** for integration adapters with realistic external API contracts.
- **Pydantic v2** for schema validation and settings management.

### Frontend

- **React + TypeScript** for robust component architecture and maintainability.
- **Vite** instead of Next.js because this project is modeled as a dedicated internal dashboard SPA backed by an independent REST API. Vite keeps the frontend deployment model simple, fast, and framework-agnostic while the backend remains fully responsible for domain orchestration.
- **TailwindCSS** for rapid, consistent, production-quality UI styling.
- **TanStack Query** for server-state management and cache invalidation.
- **Zustand** for minimal local UI state without Redux boilerplate.
- **Recharts** for lightweight dashboard visuals.

### Infrastructure & Ops

- **Docker / Docker Compose** for local parity and service orchestration.
- **Pre-commit hooks** for code quality at the contributor edge.
- **Structured JSON logging** for operational observability.
- **GitHub Actions CI** for linting, testing, and build validation.

## Architecture

The backend follows Clean Architecture principles with explicit boundaries:

- `/app/domain` – pure business entities, enums, exceptions, repository ports, domain services
- `/app/use_cases` – orchestration, workflows, transaction boundaries, system-level behavior
- `/app/infrastructure` – SQLAlchemy repositories, analytics engine, integration adapters
- `/app/interfaces` – FastAPI routes, request/response schemas, dependency wiring
- `/app/jobs` – Celery app and scheduled/async tasks

### High-level flow

```mermaid
flowchart LR
    A[Inbound Sources\nWhatsApp / Email / CSV / CRM] --> B[FastAPI Ingestion Layer]
    B --> C[Use Cases]
    C --> D[Domain Services\nScoring / Behavior / Rules]
    C --> E[Repositories]
    E --> F[(PostgreSQL)]
    C --> G[Integration Adapters]
    G --> H[Email / WhatsApp APIs]
    C --> I[Pandas Analytics Engine]
    I --> F
    J[Celery + Redis] --> C
    K[React Dashboard] --> B
```

### Design characteristics

- Framework-independent domain logic.
- Repository + Unit of Work pattern for testable persistence orchestration.
- Rule-based automation isolated from transport and storage concerns.
- Analytics engine separated from API and ORM details.
- Optional LLM integration behind a port, with no hard runtime dependency on a model provider.

## Feature set

### 1. Lead ingestion layer

- WhatsApp-style webhook ingestion
- Email-style webhook ingestion
- CSV import for CRM-style lead uploads
- Lead deduplication by email / phone
- Campaign association via campaign slug

### 2. Core domain

Primary entities:

- Lead
- Interaction
- Sale
- Campaign
- AutomationEvent

### 3. Business logic

- Multi-factor lead scoring
- Behavioral analysis
- Opportunity detection via lifecycle progression
- Follow-up intelligence and message recommendations

### 4. Automation engine

- Hot-lead priority outreach
- Stalled-opportunity follow-up
- Human-review escalation for risk signals
- Audit logging for no-op evaluations
- Celery-powered recurring automation sweeps

### 5. AI / smart layer

- Heuristic + historical scoring
- Buying / risk signal extraction from interaction content
- Message recommendation engine
- Optional LLM refinement adapter

### 6. Analytics engine

- Overview metrics
- Revenue attribution by source and campaign
- Conversion/lifecycle metrics
- Campaign performance and ROI

### 7. API layer

- Versioned REST API under `/api/v1`
- FastAPI docs under `/docs`
- Clean route organization
- Typed request / response contracts

### 8. Frontend dashboard

Pages included:

- Overview dashboard
- Leads management
- Pipeline view
- Campaign performance
- Alerts / automation panel

## Repository layout

```text
revenuepulse-ai/
├── backend/
│   ├── alembic/
│   ├── app/
│   │   ├── core/
│   │   ├── domain/
│   │   ├── infrastructure/
│   │   ├── interfaces/
│   │   ├── jobs/
│   │   └── use_cases/
│   ├── data/
│   ├── scripts/
│   └── tests/
├── docs/
├── frontend/
└── .github/workflows/
```

## Running locally with Docker

### 1. Copy environment variables

```bash
cp .env.example .env
```

### 2. Start the full stack

```bash
docker compose up --build
```

Services:

- API: `http://localhost:8000`
- API docs: `http://localhost:8000/docs`
- Frontend: `http://localhost:5173`
- PostgreSQL: `localhost:5432`
- Redis: `localhost:6379`

### 3. Seed realistic demo data

In another terminal:

```bash
docker compose exec api python scripts/seed_data.py
```

### 4. Trigger automations manually

```bash
curl -X POST http://localhost:8000/api/v1/automation/run
```

## Local development without Docker

### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -e .[dev]
alembic upgrade head
uvicorn app.main:app --reload
```

### Worker / Beat

```bash
celery -A app.jobs.celery_app.celery_app worker --loglevel=INFO
celery -A app.jobs.celery_app.celery_app beat --loglevel=INFO
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

## Demo data and flows

The repo includes:

- `backend/data/demo_campaigns.csv`
- `backend/data/demo_leads.csv`
- `backend/data/demo_interactions.csv`
- `backend/data/demo_sales.csv`
- `backend/data/example_flow.json`

These files model realistic pipeline flows, including:
- lead → inbound interaction → pricing discussion → demo request → sale
- reactivation via WhatsApp
- partner referral conversion
- budget objection and stale-opportunity handling

## Example API usage

Create a lead:

```bash
curl -X POST http://localhost:8000/api/v1/leads   -H "Content-Type: application/json"   -d '{
    "full_name": "Jordan Miles",
    "company_name": "Atlas Cloud",
    "email": "jordan@atlascloud.io",
    "source": "website_form",
    "expected_value": 18000,
    "tags": ["saas", "inbound"]
  }'
```

Ingest a WhatsApp message:

```bash
curl -X POST http://localhost:8000/api/v1/webhooks/whatsapp   -H "Content-Type: application/json"   -d '{
    "sender_name": "Jordan Miles",
    "phone": "+15551234567",
    "message": "Interested in pricing and rollout timing for April."
  }'
```

## Quality & engineering discipline

- Type hints across backend and frontend models
- Docstrings for key system modules
- Separation between domain logic and framework code
- Migration-backed persistence
- CI-ready structure
- Pre-commit quality gates
- Structured logging for runtime introspection

## Trade-offs

This project is intentionally realistic, but still optimized for a portfolio setting:

- Authentication / RBAC is left for a future milestone to keep the repository focused on sales automation and intelligence.
- Multi-tenancy is not implemented, though the architecture supports tenant-aware extensions.
- Analytics snapshots are computed on demand rather than persisted into a dedicated warehouse.

## Future improvements

- JWT/OAuth + RBAC
- Multi-tenant data partitioning
- Event bus / outbox pattern for integration reliability
- SLA-aware routing rules and rep assignment engine
- Feature flags for automation strategies
- Vector-based lead memory for retrieval-augmented messaging
- Warehouse exports and BI integrations
- Real provider adapters for Twilio, SendGrid, HubSpot, Salesforce

## Documentation

- `docs/architecture.md` – deeper system design and module boundaries
- `docs/decisions.md` – architecture decision records and trade-offs
- `docs/api.md` – endpoint catalog and payload examples
