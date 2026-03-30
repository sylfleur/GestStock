# GestStock

POC de gestion de stock avec calcul de marge en FIFO.

## Fonctionnalites

- ajout de lots produit
- vente de produits en FIFO
- calcul du cout, du revenu et de la marge
- affichage du detail du calcul
- modification et suppression des lots
- interface web simple en une seule page Bootstrap
- stockage en memoire uniquement

## Stack technique

- FastAPI
- HTML + Bootstrap
- stockage en memoire Python
- Docker
- Docker Swarm + Traefik
- GitHub Actions pour la creation de l'image GHCR

## Lancement local sans Docker

Prerequis :
- Python 3.12 ou compatible

Installation :

```bash
pip install -r requirements.txt
```

Lancement :

```bash
uvicorn app:app --reload --port 8004
```

Application disponible sur :

```text
http://127.0.0.1:8004
```

## Structure du projet

```text
app.py
templates/index.html
docker/Dockerfile
docker/standalone/docker-compose.yml
docker/swarm/docker-compose.yml
.github/workflows/docker-image.yml
```

## Docker standalone

Fichier :
- `docker/standalone/docker-compose.yml`

Lancement CLI :

```bash
docker compose --env-file docker/standalone/.env.example -f docker/standalone/docker-compose.yml up -d --build
```

Port par defaut :
- `8004`

URL :

```text
http://localhost:8004
```

### Avec Portainer standalone

1. Aller dans `Stacks`
2. Creer une nouvelle stack
3. Coller le contenu de `docker/standalone/docker-compose.yml`
4. Ajouter si besoin la variable :

```env
APP_PORT=8004
```

5. Deployer la stack

## Docker Swarm avec Traefik

Fichier :
- `docker/swarm/docker-compose.yml`

### Preconditions

- Docker Swarm deja initialise
- Traefik deja deploye dans le cluster
- reseau overlay Traefik existant, par exemple `traefik-public`
- domaine DNS pointe vers le serveur ou le load balancer
- image Docker deja publiee dans un registre accessible par les noeuds

### Variables a fournir

```env
APP_IMAGE=ghcr.io/sylfleur/geststock:latest
APP_DOMAIN=stock.exemple.com
TRAEFIK_NETWORK=traefik-public
TRAEFIK_ENTRYPOINT=websecure
TRAEFIK_CERTRESOLVER=letsencrypt
```

### Deploiement CLI

```bash
docker stack deploy -c docker/swarm/docker-compose.yml geststock
```

### Deploiement avec Portainer Swarm

1. Aller dans `Stacks`
2. Creer une nouvelle stack
3. Coller le contenu de `docker/swarm/docker-compose.yml`
4. Renseigner les variables :
   - `APP_IMAGE`
   - `APP_DOMAIN`
   - `TRAEFIK_NETWORK`
   - `TRAEFIK_ENTRYPOINT`
   - `TRAEFIK_CERTRESOLVER`
5. Deployer la stack

Une fois deploye, l'application doit etre disponible sur :

```text
https://APP_DOMAIN
```

## Image Docker et GHCR

Le workflow GitHub Actions est dans :
- `.github/workflows/docker-image.yml`

Il :
- build l'image depuis `docker/Dockerfile`
- pousse l'image sur GHCR
- publie `latest` a chaque push sur `main`
- publie aussi les tags Git de type `v*`

Image actuelle attendue :

```text
ghcr.io/sylfleur/geststock:latest
```

## Workflow de mise a jour

### Cas simple

1. Modifier le code
2. Committer
3. Pousser sur `main`
4. Attendre la fin du workflow GitHub Actions
5. Redeployer la stack Portainer ou Swarm avec l'image mise a jour

### Cas recommande pour production

Utiliser des tags d'image versions.

```bash
git tag v1.0.0
git push origin main --tags
```

Puis deployer avec :

```env
APP_IMAGE=ghcr.io/sylfleur/geststock:v1.0.0
```

Cela evite de deployer `latest` en production.

## Verification rapide cote serveur

Verifier que Traefik route bien :
- le domaine repond
- le certificat TLS est emis
- le service est attache au bon reseau Traefik
- l'image est telechargeable par les noeuds Swarm

## Notes

- pas de base de donnees
- pas de persistance disque
- les donnees sont perdues au redemarrage du conteneur
- c'est un POC demonstratif, pas une application de production complete
