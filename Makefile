.DEFAULT_GOAL := up

COMPOSE_PROJECT_NAME ?= ft_transcendence
export COMPOSE_PROJECT_NAME

COMPOSE := docker compose -p $(COMPOSE_PROJECT_NAME) --env-file .env -f compose.yaml

.PHONY: up down logs status

up:
	bash observability/scripts/deploy-with-logs.sh

down:
	$(COMPOSE) down

logs:
	$(COMPOSE) logs -f backend nginx frontend

status:
	$(COMPOSE) ps -a
