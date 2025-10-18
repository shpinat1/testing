.PHONY: dev fmt lint test migrate clean

# Development
dev:
	docker-compose -f deploy/docker-compose.yml up --build

# Format code
fmt:
	cd backend && black . && isort .
	cd frontend && npm run format

# Lint code
lint:
	cd backend && ruff check . && mypy .
	cd frontend && npm run lint

# Run tests
test:
	cd backend && pytest
	cd frontend && npm test

# Database migrations
migrate:
	cd backend && alembic upgrade head

# Clean up
clean:
	docker-compose -f deploy/docker-compose.yml down -v
	docker system prune -f
