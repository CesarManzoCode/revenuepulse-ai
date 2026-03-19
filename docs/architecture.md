# Architecture

RevenuePulse AI is designed as a modular SaaS-style sales automation platform with explicit separation between domain logic, orchestration, framework adapters, and operational infrastructure.

## System context

```mermaid
flowchart TB
    subgraph Channels
        WA[WhatsApp webhook]
        EM[Email webhook]
        CSV[CSV / CRM import]
    end

    subgraph Backend["FastAPI + Clean Architecture backend"]
        API[Interfaces / API layer]
        UC[Use cases]
        DOM[Domain services]
        REPO[Repository ports]
        INFRA[Infrastructure adapters]
        JOBS[Celery tasks]
    end

    subgraph Stores
        PG[(PostgreSQL)]
        REDIS[(Redis)]
    end

    subgraph External
        WG[WhatsApp provider]
        EG[Email provider]
        LLM[Optional LLM provider]
    end

    FE[React dashboard]

    WA --> API
    EM --> API
    CSV --> API
    FE --> API

    API --> UC
    UC --> DOM
    UC --> REPO
    REPO --> INFRA
    INFRA --> PG
    INFRA --> WG
    INFRA --> EG
    INFRA --> LLM

    JOBS --> UC
    JOBS --> REDIS
```

## Backend layers

### Domain

The domain layer contains the system's business vocabulary:

- `Lead`
- `Interaction`
- `Sale`
- `Campaign`
- `AutomationEvent`

It also owns:
- enums
- exceptions
- repository ports
- domain services such as scoring, behavior analysis, and automation rule evaluation

This layer does not import FastAPI, SQLAlchemy, Celery, or HTTP clients.

### Use cases

The use case layer coordinates workflows:

- create/import leads
- add interactions
- create sales
- run automations
- compute analytics
- manage campaigns

It is the place where transactions, orchestration, and cross-aggregate coordination happen.

### Infrastructure

Infrastructure implements the interfaces defined in the domain:

- SQLAlchemy repositories
- Unit of Work
- pandas analytics engine
- WhatsApp, email, and LLM adapters
- CSV import parser

### Interfaces

The interface layer includes:

- FastAPI routers
- request/response schemas
- dependency wiring

Controllers remain intentionally thin.

### Jobs

The jobs layer includes:

- Celery application setup
- periodic automation sweeps
- daily analytics snapshot generation

## Request lifecycle example

```mermaid
sequenceDiagram
    participant Source as Email Webhook
    participant API as FastAPI Route
    participant UC as LeadService
    participant UOW as UnitOfWork
    participant Domain as Scoring/Behavior Services
    participant DB as PostgreSQL

    Source->>API: POST /api/v1/webhooks/email
    API->>UC: ingest_email_webhook(...)
    UC->>UOW: open transaction
    UOW->>DB: fetch or create lead
    UOW->>DB: insert interaction
    UC->>Domain: refresh score + behavior
    Domain-->>UC: score breakdown + insights
    UC->>DB: update lead intelligence
    UC->>UOW: commit
    UC-->>API: enriched lead
    API-->>Source: 202 Accepted
```

## Scaling considerations

### Persistence

The repository pattern keeps application code independent of SQLAlchemy specifics. This enables:

- alternative persistence adapters
- read-model optimization
- easier future introduction of CQRS or warehouse pipelines

### Background processing

Celery isolates automation execution from synchronous API operations. Even though the demo supports manual triggering, the structure already supports:

- scheduled rule evaluation
- channel sync jobs
- snapshot generation
- future fan-out to notification workflows

### Extensibility

The optional LLM adapter is a port. Replacing the mocked provider with OpenAI, Azure OpenAI, Anthropic, or an internal model only affects the infrastructure layer.

### Product evolution

Natural next steps that fit the architecture without major rewrites:

- tenant scoping in repositories
- authentication / authorization boundaries
- event outbox for external delivery reliability
- warehouse exports for historical analytics
- A/B tested message strategies

## Frontend architecture

The dashboard is a Vite + React SPA:

- `api/` contains request hooks and server-state contracts
- `store/` contains small local UI state using Zustand
- `components/` contains reusable layout, cards, tables, and charts
- `pages/` contain route-specific composition

TanStack Query is used for server state because the dashboard is data-heavy and benefits from consistent caching and invalidation semantics.

## Operational notes

- Docker Compose orchestrates API, worker, beat, PostgreSQL, Redis, and frontend.
- Structured JSON logs support easier ingestion into log processors.
- GitHub Actions provide a baseline CI pipeline for linting, tests, and builds.
