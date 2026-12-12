# Chapitre 14 : Passer n8n en local (Docker)

## Objectif

Dans environ deux mois, tu quitteras n8n Cloud pour **n8n auto-hébergé**. Ce chapitre prépare une bascule **sans changer le code Django** : seul `N8N_WEBHOOK_URL` change.

## Concepts

- Grâce au **contrat** du chapitre 08 (`message` → `reply` / `escalate`), Django ne sait pas où vit n8n.
- **Docker** fait tourner n8n dans un conteneur, avec un **volume** pour conserver workflows et credentials.
- **`N8N_ENCRYPTION_KEY`** : clé qui chiffre tes credentials. Si tu la perds, les credentials sont perdues. Fixe-la toi-même et sauvegarde-la.
- Un n8n **local** n'est pas joignable depuis internet. C'est un avantage pour la sécurité (Django l'appelle, rien d'autre), mais ça complique les callbacks externes.

## Étapes

```powershell
git switch -c feature/ch14-n8n-local
```

### 1. Lancer n8n avec Docker Compose

Ajoute un service à ton `docker-compose.yml` (à côté de `db`) :

```yaml
  n8n:
    image: docker.n8n.io/n8nio/n8n
    restart: unless-stopped
    ports:
      - "5678:5678"
    environment:
      GENERIC_TIMEZONE: Europe/Brussels
      TZ: Europe/Brussels
      N8N_ENCRYPTION_KEY: ${N8N_ENCRYPTION_KEY}
    volumes:
      - n8n_data:/home/node/.n8n
```

Sans oublier dans `volumes:` : `n8n_data:`.

Dans `.env` (ou un `.env` lu par Compose) :

```env
N8N_ENCRYPTION_KEY=une-longue-valeur-aleatoire-que-tu-sauvegardes
```

```powershell
docker compose up -d n8n
```

Ouvre http://localhost:5678, crée le compte propriétaire.

### 2. Migrer le workflow

Méthode simple et fiable :

1. Dans **n8n Cloud** : ouvre `helpdesk-assistant` → menu → **Download** (le `.json` du chapitre 08, dans `n8n/workflows/`)
2. Dans **n8n local** : **Create workflow** → menu → **Import from file**
3. **Recrée les credentials** (clé du modèle de langage, Header Auth `X-API-Key`) : ils ne sont pas dans le fichier JSON
4. Rouvre chaque nœud qui utilise une credential et sélectionne la nouvelle
5. **Active** le workflow

Alternative en ligne de commande (dans le conteneur), utile pour automatiser :

```powershell
docker compose exec -u node n8n n8n export:workflow --all --output=/home/node/.n8n/backups/
docker compose exec -u node n8n n8n import:workflow --input=/home/node/.n8n/backups/helpdesk-assistant.json
```

### 3. Basculer Django

Dans `.env` :

```env
N8N_WEBHOOK_URL=http://localhost:5678/webhook/helpdesk-assistant
```

Rien d'autre. Relance Django et teste le chat.

Si **Django tourne aussi dans Docker** (même `docker-compose.yml`), utilise le nom du service : `http://n8n:5678/webhook/helpdesk-assistant`. Depuis un conteneur vers ta machine : `http://host.docker.internal:5678/...`.

### 4. Plan de bascule sans interruption

| Étape | Action |
|---|---|
| 1 | n8n local actif avec le même workflow et le même `X-API-Key` |
| 2 | Test direct (Thunder Client) sur l'URL de production locale |
| 3 | Change `N8N_WEBHOOK_URL`, redémarre Django |
| 4 | Passe tes tests manuels : question FAQ, question hors FAQ, mauvaise clé |
| 5 | Garde Cloud **actif quelques jours** (retour arrière = remettre l'ancienne URL) |
| 6 | Désactive ensuite le workflow Cloud |

### 5. Sécurité d'un n8n auto-hébergé

- **Ne publie pas** le port 5678 sur internet. Django appelle n8n depuis le réseau interne.
- Si tu dois l'exposer (webhook externe), passe par un **reverse proxy HTTPS** et définis `WEBHOOK_URL=https://n8n.exemple.be/` pour que n8n génère de bonnes URL.
- Garde le **Header Auth** sur le webhook même en réseau privé.
- Mets à jour l'image régulièrement (`docker compose pull n8n && docker compose up -d n8n`) et **sauvegarde le volume** `n8n_data` ainsi que `N8N_ENCRYPTION_KEY`.
- Le coût du modèle de langage reste le même, sauf si tu utilises un **modèle local** (avec Ollama par exemple, via le nœud de chat compatible dans n8n). Dans ce cas, compare qualité et vitesse avant de remplacer.

### 6. Versionner les workflows dans GitHub

Garde `n8n/workflows/*.json` dans le dépôt. À chaque modification importante du workflow :

1. **Download** depuis n8n
2. Remplace le fichier dans `n8n/workflows/`
3. `git diff` : relis (aucun secret, aucune URL privée)
4. Commit : `chore: mise à jour du workflow helpdesk-assistant`

Ainsi, l'historique du comportement de l'agent est tracé comme le reste du code.

### 7. Tester la panne

Arrête n8n (`docker compose stop n8n`) et utilise le chat : tu dois voir le **message de secours** du chapitre 10, pas une erreur 500. Relance (`docker compose start n8n`).

## Points de contrôle

- [ ] n8n local répond sur http://localhost:5678
- [ ] Le webhook local donne `{reply, escalate}` avec la bonne clé, 403 sans
- [ ] Le chat Django fonctionne uniquement en changeant `N8N_WEBHOOK_URL`
- [ ] `N8N_ENCRYPTION_KEY` est sauvegardée **hors** du dépôt (gestionnaire de mots de passe)

## À toi de jouer

1. Ajoute un **second workflow** (`helpdesk-summarize`) qui résume un ticket long, avec son propre contrat JSON. Dans Django : une 2ᵉ fonction dans `assistant/services/n8n.py`, une nouvelle variable d'environnement.
2. Écris un script PowerShell qui sauvegarde le volume `n8n_data` et les workflows.
3. Mets à jour `docs`/README du dépôt : « Comment lancer tout le projet » (venv, `.env`, `docker compose up -d`, `migrate`, `runserver`).

## Commit

```
feat: n8n local via Docker Compose
docs: procédure de bascule depuis n8n Cloud
```

## Bilan : ce que tu sais faire

Environnement VS Code · Git/GitHub (branches, PR, CI) · Django (modèles, vues, templates, admin) · SQL et ORM · authentification et rôles · intégration d'un agent n8n · tests avec mocks · PostgreSQL · déploiement et sécurité · bascule vers l'auto-hébergement.
