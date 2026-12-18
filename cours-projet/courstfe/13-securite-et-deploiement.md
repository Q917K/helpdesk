# Chapitre 13 : Sécurité et mise en ligne

## Ce qu'on va faire (en mots simples)

Sur ton PC, personne d'autre n'accède à ton site. En ligne, **tout le monde** peut essayer. Ce chapitre fait deux choses :

1. **Durcir** l'app : régler Django pour qu'il soit sûr en production
2. **Préparer le déploiement** : choisir où l'héberger et ce qu'il faut ajouter

## La check-list sécurité (ce que Django te fait gratuitement et ce que tu dois régler)

| Sujet | Protection | Ce que tu dois faire |
|---|---|---|
| Mots de passe | Chiffrés (hachés) par Django | Rien |
| Injection SQL | L'ORM paramètre les requêtes | **Ne jamais** construire du SQL avec des f-strings |
| XSS | Les templates échappent le HTML | **Ne jamais** utiliser `\|safe` ni `innerHTML` avec du contenu utilisateur |
| CSRF | Jeton dans chaque formulaire | Garder `{% csrf_token %}` partout |
| Secrets | — | `.env` jamais sur GitHub ; clé différente en production |
| `DEBUG` | — | **`False` en production** |
| Cookies | — | Les marquer « sécurisés » (HTTPS seulement) |
| Droits | — | Vérifier **côté serveur** (déjà fait au chapitre 06) |

## Les notions

- **`DEBUG=False`** : en production, une erreur affiche une page neutre. Avec `True`, n'importe qui lirait ton code et tes réglages dans la page d'erreur.
- **`ALLOWED_HOSTS`** : la liste des noms de domaine acceptés par le site.
- **HTTPS** : connexion chiffrée (le cadenas du navigateur). **Obligatoire** dès qu'il y a des mots de passe.
- **Fichiers statiques** : CSS/JS/images. En production, Django ne les sert pas lui-même : on utilise **WhiteNoise**.
- **Gunicorn** : un vrai **serveur d'application** pour Django. `runserver` n'est fait que pour le développement.
- **Variables d'environnement** : en production, elles se règlent dans le tableau de bord de l'hébergeur, pas dans un fichier.

## Étapes

1. **Branche** : `git switch -c feature/ch13-prod`
2. **Installer** `whitenoise` et `gunicorn`, régénérer `requirements.txt`.
3. **Adapter `settings.py`** (réglages de production activés quand `DEBUG` est faux).
4. **Lancer le contrôle de Django** : `python manage.py check --deploy`.
5. **Choisir l'hébergement** (voir les options).
6. **Déployer**, régler les variables d'environnement, lancer `migrate`.
7. **Tester en ligne** : inscription, ticket, chat.

## Les options d'hébergement (arbitrage)

| Option | Avantages | Inconvénients | Difficulté |
|---|---|---|---|
| **PaaS** (Render, Railway, Fly.io…) | Tu pousses le code, ils s'occupent du serveur, HTTPS inclus, base PostgreSQL à un clic | Un peu plus cher à l'usage, dépend du fournisseur | ⭐ **la plus simple** |
| **VPS + Docker** (Hetzner, OVH…) | Peu cher, contrôle total, même Docker que chez toi (tu peux y mettre n8n aussi) | Tu gères les mises à jour, la sécurité, HTTPS, sauvegardes | ⭐⭐⭐ |

**Ma recommandation :** commence par un **PaaS** pour mettre le site en ligne rapidement. Le VPS prend son sens quand tu héberges aussi n8n en local (chapitre 14).

*Je ne connais pas les prix actuels de ces services : vérifie-les sur leurs sites.*

## Comment savoir que ça marche

- `python manage.py check --deploy` ne signale plus d'avertissement important
- En ligne, `http://` redirige automatiquement vers `https://`
- Une erreur volontaire (adresse inexistante) affiche une page neutre, **sans** détails techniques
- Le style (Bootstrap) et l'admin s'affichent correctement
- Le chat fonctionne avec l'URL de **production** n8n

## À toi de jouer

Lance `python manage.py check --deploy` **avant** d'avoir modifié `settings.py` : note les avertissements. Corrige-les un par un et relance jusqu'à ce que la liste soit vide ou comprise.

## Le code

### Installer

```powershell
python -m pip install whitenoise gunicorn
python -m pip freeze | Out-File -Encoding utf8 requirements.txt
```

### `config/settings.py` : réglages de production

```python
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",   # juste après SecurityMiddleware
    # ... les autres middlewares inchangés ...
]

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"

if not DEBUG:
    SECURE_SSL_REDIRECT = True
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_HSTS_SECONDS = 3600
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    CSRF_TRUSTED_ORIGINS = [
        o for o in os.getenv("DJANGO_CSRF_TRUSTED_ORIGINS", "").split(",") if o
    ]
```

*Explication :*
- **WhiteNoise** sert les fichiers CSS/JS depuis Django en production.
- `STATIC_ROOT` : le dossier où `collectstatic` rassemble tous les fichiers statiques (il est déjà dans ton `.gitignore`).
- `if not DEBUG:` : ces réglages ne s'appliquent **qu'en production**, sinon ton serveur local se mettrait à exiger du HTTPS.
- `SECURE_SSL_REDIRECT` : redirige `http` vers `https`.
- `SESSION_COOKIE_SECURE` / `CSRF_COOKIE_SECURE` : les cookies ne voyagent qu'en HTTPS.
- `SECURE_HSTS_SECONDS` : dit au navigateur « n'utilise que HTTPS avec ce site ». **Commence bas (3600 = 1 heure)** : si tu te trompes, c'est difficile à annuler. Augmente-le plus tard.
- `SECURE_PROXY_SSL_HEADER` : l'hébergeur termine le HTTPS en amont ; cette ligne dit à Django de lui faire confiance pour savoir que la connexion d'origine était sécurisée.
- `CSRF_TRUSTED_ORIGINS` : l'adresse complète de ton site (ex. `https://monsite.onrender.com`) à mettre dans la variable d'environnement.

### Commande de démarrage en production

```
gunicorn config.wsgi:application
```

*Explication :* « lance l'application définie dans `config/wsgi.py` ». C'est la **commande de démarrage** à donner à l'hébergeur.

### Commandes à lancer à chaque déploiement

```
python manage.py collectstatic --noinput
python manage.py migrate
```

### Variables d'environnement à régler chez l'hébergeur

```
DJANGO_SECRET_KEY=<nouvelle clé, différente de celle de ton PC>
DJANGO_DEBUG=0
DJANGO_ALLOWED_HOSTS=monsite.onrender.com
DJANGO_CSRF_TRUSTED_ORIGINS=https://monsite.onrender.com
DATABASE_URL=<fournie par l'hébergeur>
N8N_WEBHOOK_URL=<URL de production>
N8N_API_KEY=<clé>
```

### Le contrôle final

```powershell
python manage.py check --deploy
```

## Commit

```powershell
git add .
git commit -m "chore: réglages de production (WhiteNoise, Gunicorn, cookies sécurisés)"
git push -u origin feature/ch13-prod
```
