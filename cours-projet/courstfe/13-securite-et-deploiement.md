# Chapitre 13 : Sécurité et déploiement

## Objectif

Rendre l'app prête pour internet : réglages de production, fichiers statiques, serveur d'application, secrets, hébergement.

## Concepts

- `runserver` est un serveur de **développement**. En production, on utilise un serveur WSGI (**Gunicorn**) derrière HTTPS (chapitre 4 du cours IBM).
- `DEBUG=1` en production est une faille : il affiche le code et les réglages à l'écran.
- **Défense en profondeur** : cookies sécurisés, HTTPS, secrets hors du code, droits minimaux, sauvegardes.

## Étapes

```powershell
git switch -c feature/ch13-production
```

### 1. Réglages de production (`settings.py`)

```python
CSRF_TRUSTED_ORIGINS = [o for o in os.getenv("DJANGO_CSRF_TRUSTED_ORIGINS", "").split(",") if o]

if not DEBUG:
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")   # derrière un proxy HTTPS
    SECURE_SSL_REDIRECT = True
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_HSTS_SECONDS = 3600          # commence petit ; augmente quand tout est stable
    SECURE_CONTENT_TYPE_NOSNIFF = True
```

Dans `.env` de production : `DJANGO_ALLOWED_HOSTS=helpdesk.exemple.be`, `DJANGO_CSRF_TRUSTED_ORIGINS=https://helpdesk.exemple.be`.

### 2. Fichiers statiques avec WhiteNoise et Gunicorn

```powershell
pip install gunicorn whitenoise
pip freeze > requirements.txt
```

```python
# settings.py
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",     # juste après SecurityMiddleware
    # ... le reste ...
]
STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
```

```powershell
python manage.py collectstatic --noinput
```

Commande de démarrage sur le serveur (Linux) : `gunicorn config.wsgi:application --bind 0.0.0.0:8000`
(Gunicorn ne tourne pas sous Windows : ce n'est pas un problème, il sert sur le serveur.)

### 3. Auditer avec Django

```powershell
python manage.py check --deploy
```

Lis chaque avertissement et corrige. Lance-le avec `DJANGO_DEBUG=0` pour avoir un résultat réaliste.

### 4. Checklist sécurité propre à ce projet

| Risque | Mesure |
|---|---|
| Fuite de secrets | `.env` hors Git ; secrets de déploiement dans GitHub Secrets ou dans l'hébergeur |
| Accès aux tickets d'autrui | Filtrage dans `get_queryset` + tests (chapitre 12) |
| XSS dans le chat | `textContent` côté JS, auto-échappement des templates Django |
| Injection SQL | ORM uniquement ; pas de SQL concaténé à la main |
| Webhook n8n ouvert | Header Auth obligatoire ; URL jamais publique dans le front |
| Coût de l'IA | Limite de messages par minute (chapitre 10), longueur du message limitée |
| Prompt injection | L'agent n'a **aucun outil dangereux** ; Django décide des actions |
| Brute force sur la connexion | Envisage `django-axes` ou un limiteur au niveau du proxy |
| Admin exposé | Change l'URL `/admin/`, ou restreins par IP / VPN |
| Perte de données | Sauvegardes `pg_dump` régulières, **testées** |

### 5. Choisir l'hébergement

| Option | Pour | Contre |
|---|---|---|
| **PaaS** (Render, Railway, Fly.io…) | Déploiement simple depuis GitHub, HTTPS inclus, base gérée | Coût selon l'usage, moins de contrôle |
| **VPS + Docker** | Contrôle total, tout au même endroit (Django, PostgreSQL, n8n) | Tu administres le serveur (mises à jour, sauvegardes, sécurité) |
| **Cloud « conteneurs »** (ex. IBM Code Engine vu au cours) | Évolutif, adapté à l'entreprise | Plus de concepts à apprendre |

Conseil pour un projet de fin d'études : **PaaS d'abord** pour avoir une démo en ligne rapidement ; VPS si tu veux héberger n8n toi-même au même endroit. Compare les offres et prix actuels avant de choisir : ils changent.

### 6. Déploiement automatique depuis GitHub

La plupart des PaaS se branchent sur le dépôt : un push sur `main` (qui a passé la CI) redéploie. Les variables du `.env` se saisissent dans l'interface de l'hébergeur. Ordre classique des commandes à chaque déploiement : `pip install -r requirements.txt` → `collectstatic` → `migrate` → démarrage de Gunicorn.

### 7. Créer le premier compte admin en production

```powershell
python manage.py createsuperuser
```

(via la console de l'hébergeur). Utilise un mot de passe long, unique, dans ton gestionnaire de mots de passe.

## Points de contrôle

- [ ] `python manage.py check --deploy` sans avertissement bloquant
- [ ] L'app s'ouvre en HTTPS avec les styles (statiques OK)
- [ ] Connexion, création de ticket et assistant fonctionnent en ligne
- [ ] `DEBUG` est à `0` : une erreur affiche une page générique, pas le code

## À toi de jouer

1. Mets en place une page `404.html` et `500.html` personnalisées.
2. Ajoute un `LOGGING` dans `settings.py` qui écrit les erreurs sur la sortie standard (les PaaS les collectent).
3. Déploie une version de test, puis relis ton tableau de risques : lesquels restent à traiter ?

## Commit

```
feat: réglages de production, Gunicorn, WhiteNoise
docs: checklist de sécurité et d'hébergement
```
