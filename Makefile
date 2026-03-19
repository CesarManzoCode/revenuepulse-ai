COMPOSE=docker compose

up:
	$(COMPOSE) up --build

down:
	$(COMPOSE) down -v

logs:
	$(COMPOSE) logs -f

seed:
	$(COMPOSE) exec api python scripts/seed_data.py

lint-backend:
	cd backend && python -m ruff check app tests

lint-frontend:
	cd frontend && npm run lint

test:
	cd backend && python -m pytest

migrate:
	$(COMPOSE) exec api alembic upgrade head
