# Architecture Decisions

This document captures major design decisions in ADR-style form.

---

## ADR-001: Use Clean Architecture boundaries

**Status:** Accepted

### Context
The project is intended to demonstrate senior-level engineering quality and should avoid framework-centric business logic.

### Decision
Separate the backend into:
- domain
- use_cases
- infrastructure
- interfaces
- jobs

### Consequences
**Positive**
- business logic remains portable and testable
- controllers stay thin
- infrastructure can evolve without rewriting domain logic

**Negative**
- more files and mapping code
- higher upfront design cost

---

## ADR-002: Choose FastAPI over Django / Flask

**Status:** Accepted

### Context
The system requires a typed API, clean documentation, and modern async-capable ergonomics.

### Decision
Use FastAPI with Pydantic v2 and SQLAlchemy 2.0.

### Consequences
**Positive**
- strong typing
- automatic OpenAPI docs
- lightweight service composition

**Negative**
- more explicit infrastructure wiring compared to batteries-included frameworks

---

## ADR-003: Choose Vite over Next.js

**Status:** Accepted

### Context
The frontend is an internal operator dashboard that consumes a dedicated backend REST API.

### Decision
Use Vite + React + TypeScript instead of Next.js.

### Consequences
**Positive**
- simpler deployment model
- faster dev/build loop
- clearer decoupling between frontend and backend

**Negative**
- no SSR or file-based routing
- fewer full-stack framework conveniences

---

## ADR-004: Use Celery + Redis for automation jobs

**Status:** Accepted

### Context
Automation sweeps, daily analytics snapshots, and future integrations require background execution.

### Decision
Use Celery with Redis as both broker and result backend.

### Consequences
**Positive**
- battle-tested worker model
- periodic scheduling support
- future-friendly for higher async workload

**Negative**
- more moving parts than an in-process scheduler

---

## ADR-005: Use repository + unit of work pattern

**Status:** Accepted

### Context
Business logic should not depend directly on SQLAlchemy sessions.

### Decision
Define repository ports in the domain and implement a SQLAlchemy Unit of Work in infrastructure.

### Consequences
**Positive**
- transaction boundaries stay explicit
- orchestration code remains persistence-agnostic
- easier to test application workflows

**Negative**
- added mapping and ceremony

---

## ADR-006: Keep LLM integration optional

**Status:** Accepted

### Context
The system must include an AI layer, but it should not hard-depend on a paid model provider to run locally.

### Decision
Implement message refinement through an optional provider port. Default behavior remains deterministic and heuristic.

### Consequences
**Positive**
- local setup works offline / without API keys
- architecture still demonstrates AI extensibility
- avoids vendor lock-in

**Negative**
- demo behavior is less “generative” unless configured with a real provider

---

## ADR-007: Use pandas for analytics read models

**Status:** Accepted

### Context
Analytics should feel more realistic than simple aggregate queries and should showcase data handling capability.

### Decision
Use pandas-based analytics transformations fed by repository data.

### Consequences
**Positive**
- expressive aggregations
- easy future export/reporting evolution
- demonstrates a more data-aware backend

**Negative**
- not optimized for very large-scale datasets without warehousing / batch processing
