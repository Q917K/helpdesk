# Chapitre 11 : Passer à PostgreSQL

## Objectif

Remplacer SQLite par PostgreSQL **sans perdre tes données** ni changer le code de l'app, et en profiter pour améliorer la recherche FAQ.

## Concepts

- Pourquoi quitter SQLite ? Peu de gestion de la **concurrence** (plusieurs utilisateurs en même temps), peu de fonctions avancées, pas adapté à un serveur de production.
- Grâce à l'**ORM**, ton code ne change pas : seules les `DATABASES` changent. C'est exactement l'avantage vu au chapitre 2 du cours IBM.
- Une **URL de base** (`postgres://user:mdp@hôte:port/base`) tient en une variable d'environnement.

## Étapes

```powershell
git switch -c feature/ch11-postgresql
```

### 1. Lancer PostgreSQL avec Docker

Installe Docker Desktop, puis crée `docker-compose.yml` à la racine :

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

```powershell
docker compose up -d db
docker compose ps          # le service doit être "running"
```

### 2. Installer les pilotes

```powershell
pip install "psycopg[binary]" dj-database-url
pip freeze > requirements.txt
```

### 3. Configurer la base par variable d'environnement (`settings.py`)

Remplace le bloc `DATABASES` :

```python
import dj_database_url

DATABASES = {
    "default": dj_database_url.config(
        default=f"sqlite:///{BASE_DIR / 'db.sqlite3'}",   # valeur par défaut = SQLite
        conn_max_age=600,
    )
}
```

Tant que `DATABASE_URL` est absente, tu restes en SQLite : pratique pour les tests et la CI.

### 4. Exporter les données de SQLite (avant de changer d'URL !)

```powershell
python manage.py dumpdata --natural-foreign --natural-primary -e contenttypes -e auth.Permission --indent 2 -o data.json
```

> Utilise `-o` plutôt que `>` : la redirection de PowerShell peut écrire le fichier dans le mauvais encodage et le casser.

`data.json` contient des données réelles (emails, hachages de mots de passe) : il est déjà dans `.gitignore`. Ne le commite jamais.

### 5. Basculer sur PostgreSQL

Dans `.env` :

```env
DATABASE_URL=postgres://helpdesk:change-moi@localhost:5432/helpdesk
```

```powershell
python manage.py migrate
python manage.py loaddata data.json
```

`loaddata` recale automatiquement les séquences d'identifiants de PostgreSQL.

### 6. Vérifier

```powershell
python manage.py shell -c "from tickets.models import Ticket; print(Ticket.objects.count())"
```

Compare avec le nombre de tickets avant migration. Connecte-toi avec tes comptes existants : ils doivent fonctionner.

### 7. Bonus : recherche plein texte pour la FAQ

Dans `INSTALLED_APPS`, ajoute `"django.contrib.postgres"`. Puis dans `faq/services.py`, version PostgreSQL de `search_faq` :

```python
from django.contrib.postgres.search import SearchVector, SearchQuery, SearchRank
from django.db import connection

def search_faq(query: str, limit: int = 5):
    qs = FAQEntry.objects.filter(is_published=True)
    if connection.vendor != "postgresql":
        return _search_simple(qs, query, limit)        # l'ancienne version du chapitre 07
    vector = SearchVector("question", weight="A", config="french") + \
             SearchVector("answer", weight="B", config="french")
    sq = SearchQuery(query, config="french")
    return (qs.annotate(rank=SearchRank(vector, sq))
              .filter(rank__gt=0.01).order_by("-rank")[:limit])
```

Renomme l'ancienne fonction `_search_simple(qs, query, limit)`. Le **stemming** français gère « oublié / oublier », et le classement trie par pertinence. Tu gardes un repli pour SQLite.

## Points de contrôle

- [ ] `docker compose ps` : `db` tourne
- [ ] `python manage.py dbshell` ouvre `psql` (ou vérifie avec ton client SQL de VS Code)
- [ ] Tes tickets, utilisateurs et FAQ sont présents
- [ ] La recherche FAQ trouve « oublié » pour une entrée contenant « oublier »

## À toi de jouer

1. Dans `psql` : `\dt` pour lister les tables, puis écris la requête SQL du chapitre 04 (tickets ouverts avec auteur) et compare avec SQLite.
2. Ajoute un **index** sur `Ticket.status` (`db_index=True`), génère la migration, et lis le SQL avec `sqlmigrate`.
3. Fais une sauvegarde : `docker compose exec db pg_dump -U helpdesk helpdesk > sauvegarde.sql` (puis réfléchis : où la stocker, et qui y a accès ?).

## Commit

```
feat: migration vers PostgreSQL via DATABASE_URL et recherche FAQ plein texte
```

Ajoute aussi `DATABASE_URL=` (vide) dans `.env.example`.
