.DEFAULT_GOAL := up

.PHONY: up down logs status seed

up:
# 	@if [ ! -f .env ]; then \
# 		echo "Missing .env. Set DB_PASSWORD, DJANGO_SECRET_KEY, and CSRF_TRUSTED_ORIGINS first." >&2; \
# 		exit 1; \
# 	fi
	docker compose build
	docker compose up -d postgres
	docker compose run --rm backend python manage.py migrate
	docker compose up -d

down:
	docker compose down

logs:
	docker compose logs -f backend nginx frontend

status:
	docker compose ps

seed:
	@test -n "$(SEED_EMAIL)" || (echo "Usage: make seed SEED_EMAIL=your-account@example.com"; exit 2)
	docker compose run --rm backend python manage.py seed_demo_business --owner-email "$(SEED_EMAIL)"