# My-App Docker Management Makefile
# Quick commands for common Docker tasks

.PHONY: help build up down restart logs clean test test-unit test-integration backend-shell frontend-shell db-shell

# Default target
help:
	@echo "My-App Docker Management Commands:"
	@echo ""
	@echo "🚀 Development:"
	@echo "  make up          - Start all services"
	@echo "  make build       - Build and start all services"
	@echo "  make down        - Stop all services"
	@echo "  make restart     - Restart all services"
	@echo "  make clean       - Stop and remove all containers, volumes, and images"
	@echo ""
	@echo "📋 Logs:"
	@echo "  make logs        - Show logs for all services"
	@echo "  make logs-backend - Show backend logs only"
	@echo "  make logs-frontend - Show frontend logs only"
	@echo "  make logs-db     - Show database logs only"
	@echo ""
	@echo "🧪 Testing:"
	@echo "  make test        - Run all tests"
	@echo "  make test-unit   - Run unit tests only"
	@echo "  make test-integration - Run integration tests only"
	@echo "  make test-watch  - Run tests in watch mode"
	@echo ""
	@echo "💻 Shell Access:"
	@echo "  make backend-shell - Open shell in backend container"
	@echo "  make frontend-shell - Open shell in frontend container"
	@echo "  make db-shell    - Open PostgreSQL shell"
	@echo ""
	@echo "🔧 Utilities:"
	@echo "  make status      - Show container status"
	@echo "  make ps          - Show running containers"
	@echo "  make migrate     - Run database migrations"
	@echo "  make seed        - Seed database with test data"

# Development commands
up:
	@echo "🚀 Starting all services..."
	docker-compose up -d

build:
	@echo "🔨 Building and starting all services..."
	docker-compose up --build -d

down:
	@echo "⏹️  Stopping all services..."
	docker-compose down

restart:
	@echo "🔄 Restarting all services..."
	docker-compose restart

clean:
	@echo "🧹 Cleaning up all containers, volumes, and images..."
	docker-compose down -v --rmi all --remove-orphans
	docker system prune -f

# Logs
logs:
	@echo "📋 Showing logs for all services..."
	docker-compose logs -f

logs-backend:
	@echo "📋 Showing backend logs..."
	docker-compose logs -f backend

logs-frontend:
	@echo "📋 Showing frontend logs..."
	docker-compose logs -f frontend

logs-db:
	@echo "📋 Showing database logs..."
	docker-compose logs -f db

# Testing
test:
	@echo "🧪 Running all tests..."
	docker-compose exec backend python -m pytest tests/ -v

test-unit:
	@echo "🧪 Running unit tests..."
	docker-compose exec backend python -m pytest tests/unit/ -v

test-integration:
	@echo "🧪 Running integration tests..."
	docker-compose exec backend python -m pytest tests/integration/ -v

test-watch:
	@echo "🧪 Running tests in watch mode..."
	docker-compose exec backend python -m pytest tests/ -v --tb=short -f

test-analysis:
	@echo "🧪 Running AI analysis tests..."
	docker-compose exec backend pytest tests/unit/test_openai_analysis_service.py tests/integration/test_analysis_api.py -v

# Shell access
backend-shell:
	@echo "💻 Opening backend shell..."
	docker-compose exec backend bash

frontend-shell:
	@echo "💻 Opening frontend shell..."
	docker-compose exec frontend sh

db-shell:
	@echo "💻 Opening PostgreSQL shell..."
	docker-compose exec db psql -U user -d myapp

# Utilities
status:
	@echo "🔧 Container status:"
	docker-compose ps

ps:
	@echo "🔧 Running containers:"
	docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"

migrate:
	@echo "🔧 Running database migrations..."
	docker-compose exec backend python -m alembic upgrade head

seed:
	@echo "🔧 Seeding database..."
	docker-compose exec backend python -c "from app.core.db import seed_database; seed_database()"

# Development helpers
install-backend:
	@echo "📦 Installing backend dependencies..."
	docker-compose exec backend pip install -r requirements.txt

install-frontend:
	@echo "📦 Installing frontend dependencies..."
	docker-compose exec frontend npm install

lint-backend:
	@echo "🔍 Linting backend code..."
	docker-compose exec backend python -m flake8 app/

lint-frontend:
	@echo "🔍 Linting frontend code..."
	docker-compose exec frontend npm run lint

# Quick development workflow
dev: build
	@echo "🚀 Development environment ready!"
	@echo "Backend: http://localhost:8000"
	@echo "Frontend: http://localhost:3000"
	@echo "Database: localhost:5432"
	@make logs

# Production-like testing
prod-test: build test
	@echo "✅ Production testing complete!"