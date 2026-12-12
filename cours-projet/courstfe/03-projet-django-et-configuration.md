# Chapitre 03 : Projet Django et configuration

## Objectif

Créer le projet Django, le découper en apps, et sortir les secrets du code grâce à un fichier `.env`.

## Concepts

- **Projet** : le conteneur (réglages, URL racine). **App** : un morceau fonctionnel réutilisable (utilisateurs, tickets, FAQ…).
- **Variables d'environnement** : les valeurs qui changent selon la machine (clé secrète, URL n8n, mot de passe base) vivent hors du code.

## Découpage en apps

| App | Rôle |
|---|---|
| `accounts` | Utilisateur personnalisé, inscription, rôles |
| `tickets` | Tickets et messages |
| `faq` | Questions / réponses |
| `assistant` | Chat IA et appels à n8n |

## Étapes

### 1. Branche et installation

```powershell
git switch -c feature/ch03-projet-django
pip install django python-dotenv requests
```

### 2. Créer le projet **dans le dossier courant** (note le point final)

```powershell
django-admin startproject config .
python manage.py startapp accounts
python manage.py startapp tickets
python manage.py startapp faq
python manage.py startapp assistant
```

Résultat : `manage.py`, le dossier `config/` (réglages) et un dossier par app.

### 3. Enregistrer les apps (`config/settings.py`)

```python
INSTALLED_APPS = [
    # ... apps Django par défaut ...
    "accounts",
    "tickets",
    "faq",
    "assistant",
]
```

### 4. Variables d'environnement

Crée `.env` (jamais commité) :

```env
DJANGO_SECRET_KEY=change-moi-par-une-longue-valeur-aleatoire
DJANGO_DEBUG=1
DJANGO_ALLOWED_HOSTS=127.0.0.1,localhost
N8N_WEBHOOK_URL=
N8N_API_KEY=
```

Crée `.env.example` (commité) : même contenu **sans les vraies valeurs**, pour documenter ce qu'il faut remplir.

Génère une vraie clé :

```powershell
python -c "from django.core.management.utils import get_random_secret_key as k; print(k())"
```

### 5. Lire le `.env` dans `config/settings.py`

```python
import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

SECRET_KEY = os.environ["DJANGO_SECRET_KEY"]          # plante si absente : voulu
DEBUG = os.getenv("DJANGO_DEBUG", "0") == "1"
ALLOWED_HOSTS = [h for h in os.getenv("DJANGO_ALLOWED_HOSTS", "").split(",") if h]

N8N_WEBHOOK_URL = os.getenv("N8N_WEBHOOK_URL", "")
N8N_API_KEY = os.getenv("N8N_API_KEY", "")
```

Remplace aussi dans `settings.py` : langue et fuseau.

```python
LANGUAGE_CODE = "fr-be"
TIME_ZONE = "Europe/Brussels"
```

### 6. Figer les dépendances

```powershell
pip freeze > requirements.txt
```

### 7. **Ne lance pas encore `migrate`**

Au chapitre 04, on crée d'abord le modèle utilisateur personnalisé. Le faire **après** la première migration est très pénible : c'est la raison de cet ordre.

## Points de contrôle

- [ ] `python manage.py check` affiche « no issues »
- [ ] Le `.env` n'est pas dans `git status`
- [ ] Le `.env.example` y est

## À toi de jouer

1. Supprime `DJANGO_SECRET_KEY` de ton `.env` et lance `python manage.py check` : lis l'erreur. Remets-la.
2. Ajoute une variable `SITE_NAME=Helpdesk` et lis-la dans `settings.py` avec une valeur par défaut.

## Commit

```
feat: projet Django, apps et configuration par variables d'environnement
```

Puis PR → merge → `git switch main` → `git pull`.
