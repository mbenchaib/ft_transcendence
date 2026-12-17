.DEFAULT_GOAL := up

COMPOSE := docker compose -p ft_transcendence --env-file .env -f compose.yaml

.PHONY: up down logs status

up:
	bash observability/scripts/deploy-with-logs.sh

down:
	$(COMPOSE) down

logs:
	$(COMPOSE) logs -f backend nginx frontend

status:
	$(COMPOSE) ps -a
