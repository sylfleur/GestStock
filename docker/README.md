# Docker

## Arborescence

- `docker/Dockerfile`: image de l'application
- `docker/standalone/docker-compose.yml`: usage Docker standalone ou Portainer standalone
- `docker/swarm/docker-compose.yml`: usage Docker Swarm ou Portainer Swarm
- `docker/swarm/.env.example`: variables d'environnement pour le deploiement Swarm
- `docker/standalone/.env.example`: variable d'environnement pour le port local

## Standalone

Usage CLI :

```bash
docker compose --env-file docker/standalone/.env.example -f docker/standalone/docker-compose.yml up -d --build
```

Usage Portainer standalone :
- choisir `docker/standalone/docker-compose.yml`
- si besoin, definir `APP_PORT=8004` dans les variables d'environnement

## Swarm + Traefik

Usage CLI :

```bash
cp docker/swarm/.env.example docker/swarm/.env
docker stack deploy -c docker/swarm/docker-compose.yml geststock
```

Usage Portainer Swarm :
- deployer une stack avec le contenu de `docker/swarm/docker-compose.yml`
- renseigner les variables `APP_IMAGE`, `APP_DOMAIN`, `TRAEFIK_NETWORK`, `TRAEFIK_ENTRYPOINT`, `TRAEFIK_CERTRESOLVER`
- verifier que le reseau overlay Traefik existe deja

En mode Swarm, l'image doit etre deja disponible dans un registre accessible par les noeuds.

## Workflow Git

Le workflow GitHub Actions dans `.github/workflows/docker-image.yml` :
- construit l'image depuis `docker/Dockerfile`
- pousse l'image dans GHCR
- publie `latest` sur chaque push sur `main`
- publie aussi les tags Git `v*`

Exemple :
- `git tag v1.0.0`
- `git push origin main --tags`

Image obtenue :
- `ghcr.io/<owner>/geststock:latest`
- `ghcr.io/<owner>/geststock:v1.0.0`
