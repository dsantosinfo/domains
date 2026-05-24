# Makefile for DomainSearchAI

.PHONY: install dev test lint clean docker-up docker-down

# Install dependencies
install:
	pip install -r requirements.txt

# Run development server
dev:
	uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Run tests
test:
	pytest --cov=app tests/

# Run tests with verbose output
test-verbose:
	pytest -v --cov=app --cov-report=term-missing tests/

# Lint code
lint:
	flake8 app tests
	mypy app

# Clean Python cache
clean:
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	find . -type d -name ".pytest_cache" -delete
	find . -type d -name ".mypy_cache" -delete

# Docker commands
docker-up:
	docker-compose up -d

docker-up-full:
	docker-compose --profile full up -d

docker-down:
	docker-compose down

docker-logs:
	docker-compose logs -f

docker-build:
	docker-compose build

# Database commands
db-migrate:
	alembic upgrade head

db-migration:
	alembic revision --autogenerate -m "$(message)"

# Run in background
start:
	nohup uvicorn app.main:app --host 0.0.0.0 --port 8000 > app.log 2>&1 &
	echo "Server started on port 8000"

# Stop server
stop:
	pkill -f "uvicorn app.main:app" || true

# Health check
health:
	curl http://localhost:8000/health
