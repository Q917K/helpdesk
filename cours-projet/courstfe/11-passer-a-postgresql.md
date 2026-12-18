# Chapitre 11 : Passer à PostgreSQL

## Ce qu'on va faire (en mots simples)

Jusqu'ici tu utilises **SQLite** : toute la base tient dans **un seul fichier** (`db.sqlite3`). C'est parfait pour apprendre, mais limité : peu adapté à plusieurs utilisateurs en même temps, et pas conçu pour un vrai serveur.

**PostgreSQL** est une vraie base de données serveur, robuste, très utilisée en production. On va :

1. lancer PostgreSQL **dans Docker** (sans l'installer sur ton PC)
2. dire à Django de l'utiliser
3. **déplacer tes données** de SQLite vers PostgreSQL
4. (optionnel) améliorer la recherche FAQ

## Les notions

### Docker, en une image
**Docker** fait tourner un programme dans une **boîte isolée** (un *conteneur*). Au lieu d'installer PostgreSQL sur Windows, tu lances une boîte « PostgreSQL » toute prête, que tu peux détruire et refaire en une commande.

- **Image** : le modèle de la boîte (ex. `postgres:16`)
- **Conteneur** : la boîte en train de tourner
- **Volume** : un espace **qui survit** à la destruction de la boîte (sans lui, tu perds les données)
- **Docker Compose** : un fichier `docker-compose.yml` qui décrit les boîtes à lancer

### L'URL de base de données
Une seule ligne décrit la connexion :

```
postgres://utilisateur:motdepasse@serveur:port/nom_de_la_base
```
La bibliothèque `dj-database-url` la transforme en réglage Django. **Avantage** : tu changes de base en modifiant `.env`, pas le code.

### Pourquoi garder SQLite en secours ?
Si `DATABASE_URL` n'est pas défini, on retombe sur SQLite : les nouveaux venus peuvent lancer le projet sans Docker.

### Déplacer les données
- `dumpdata` : **exporte** la base en un fichier JSON
- `loaddata` : **importe** ce fichier dans une autre base

## Étapes

1. **Prérequis** : installer **Docker Desktop** (Windows) et le lancer.
2. **Branche** : `git switch -c feature/ch11-postgres`
3. **Exporter** les données SQLite (avant de changer de base !).
4. **Créer `docker-compose.yml`** et lancer PostgreSQL.
5. **Installer** `psycopg` (le « pilote » Python pour PostgreSQL) et `dj-database-url`.
6. **Modifier `settings.py`** pour lire `DATABASE_URL`.
7. **Créer les tables** dans PostgreSQL (`migrate`), puis **importer** les données.
8. **Régénérer** `requirements.txt`, mettre à jour `.env.example`.

## Comment savoir que ça marche

- `docker compose ps` montre `db` en état `running`
- `python manage.py migrate` se termine sans erreur
- Tes tickets et FAQ sont toujours là, après import
- Le fichier `db.sqlite3` n'est plus modifié quand tu utilises le site

## À toi de jouer

Arrête le conteneur (`docker compose down`), relance-le (`docker compose up -d`) : tes données doivent **toujours** être là, grâce au volume. Puis essaie `docker compose down -v` (le `-v` supprime le volume) et constate la perte. C'est ce qui arrive si on oublie le volume.

## Le code

### 1. Exporter les données (avant tout changement)

```powershell
python manage.py dumpdata --natural-foreign --natural-primary `
  -e contenttypes -e auth.permission -e admin.logentry -e sessions `
  --indent 2 -o data.json
```

*Explication :* on exclut les tables techniques que Django recrée tout seul. `-o data.json` écrit dans un fichier. **`data.json` contient de vraies données** : il est dans `.gitignore`, ne le commite pas.

### 2. `docker-compose.yml` (à la racine)

```yaml
services:
  db:
    image: postgres:16
    environment:
      POSTGRES_DB: helpdesk
      POSTGRES_USER: helpdesk
      POSTGRES_PASSWORD: change-moi
    ports:
      - "5432:5432"
    volumes:
      - pgdata:/var/lib/postgresql/data

volumes:
  pgdata:
```

*Explication :* `image` = le modèle ; `environment` = nom de la base, utilisateur, mot de passe ; `ports` = « le port 5432 de ma boîte est accessible sur le port 5432 de mon PC » ; `volumes` = la **mémoire durable** des données. Le mot de passe est ici pour du **développement local uniquement**.

Lancer :

```powershell
docker compose up -d
```

### 3. Installer les bibliothèques

```powershell
python -m pip install "psycopg[binary]" dj-database-url
python -m pip freeze | Out-File -Encoding utf8 requirements.txt
```

### 4. `.env`

```env
DATABASE_URL=postgres://helpdesk:change-moi@localhost:5432/helpdesk
```

### 5. `config/settings.py`

Remplace le bloc `DATABASES` par :

```python
import dj_database_url

DATABASES = {
    "default": dj_database_url.config(
        default=f"sqlite:///{BASE_DIR / 'db.sqlite3'}",
        conn_max_age=600,
    )
}
```

*Explication :* `dj_database_url.config()` lit `DATABASE_URL`. S'il n'existe pas, il utilise SQLite (le `default`). `conn_max_age=600` garde les connexions ouvertes 10 minutes pour être plus rapide.

### 6. Créer les tables puis importer

```powershell
python manage.py migrate
python manage.py loaddata data.json
```

*Si `loaddata` signale une erreur de doublon*, c'est que `migrate` a déjà créé certaines lignes ; relance en repartant d'une base vide (`docker compose down -v` puis `up -d` puis `migrate`).

### 7. (Optionnel) Meilleure recherche FAQ avec PostgreSQL

Ajoute `"django.contrib.postgres"` à `INSTALLED_APPS`, puis dans `faq/services.py` :

```python
from django.contrib.postgres.search import SearchQuery, SearchRank, SearchVector
from django.db import connection


def search_faq(query, limit=5):
    entries = FAQEntry.objects.filter(is_published=True)
    query = (query or "").strip()
    if not query:
        return entries[:limit]
    if connection.vendor != "postgresql":
        ...  # garde ta recherche simple actuelle
    vector = SearchVector("question", weight="A", config="french") + SearchVector("answer", weight="B", config="french")
    sq = SearchQuery(query, config="french")
    return (
        entries.annotate(rank=SearchRank(vector, sq))
        .filter(rank__gt=0.01)
        .order_by("-rank")[:limit]
    )
```

*Explication :* la **recherche plein texte** comprend les mots de la langue (pluriels, conjugaisons en français). `weight="A"` : un mot trouvé dans la **question** compte plus que dans la réponse. `SearchRank` donne un **score** de pertinence. La partie `...` signifie : garde ici ton code du chapitre 07 pour le cas SQLite.

## Commit

```powershell
git add docker-compose.yml requirements.txt .env.example config/settings.py faq/services.py
git commit -m "feat: PostgreSQL via Docker et DATABASE_URL"
git push -u origin feature/ch11-postgres
```
