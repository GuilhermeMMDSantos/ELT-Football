include .env
DOCKER_COMPOSE=docker compose -f docker-compose.yml
DHI_REGISTRY = dhi.io


up: init
	$(DOCKER_COMPOSE) up


init:
	mkdir -p ./data/postgresql
	mkdir -p ./data/seaweedfs
	mkdir -p ./secrets/
	@printf '%s' "$(POSTGRES_PASSWORD)" > ./secrets/db_password.txt;
	@printf '{"identities":[{"name":"pipeline","credentials":[{"accessKey":"%s","secretKey":"%s"}],"actions":["Admin","Read","Write","List"]}]}\n' "$(S3_ACCESS_KEY)" "$(S3_SECRET_KEY)" > ./secrets/s3.json

down:
	$(DOCKER_COMPOSE) down

clean:
	sudo rm -rf ./data/postgresql
	sudo rm -rf ./data/seaweedfs
	sudo rm -rf ./secrets/
	$(DOCKER_COMPOSE) down -v

.PHONY: init docker-login up down clean