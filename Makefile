include .env
DOCKER_COMPOSE=docker compose -f docker-compose.yml

all: 
	mkdir -p ./data/postgresql
	mkdir -p ./data/seaweedfs
	mkdir -p ./secrets/
	@printf '%s' "$(POSTGRES_PASSWORD)" > ./secrets/db_password.txt;
	@printf '{"identities":[{"name":"pipeline","credentials":[{"accessKey":"%s","secretKey":"%s"}],"actions":["Admin","Read","Write","List"]}]}\n' "$(S3_ACCESS_KEY)" "$(S3_SECRET_KEY)" > ./secrets/s3.json

up:
	$(DOCKER_COMPOSE) up

down:
	$(DOCKER_COMPOSE) down

.PHONY: all up down