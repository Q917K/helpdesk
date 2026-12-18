# Chapitre 03 : Projet Django et configuration — ✅ fait, avec corrections à apporter

## Ce que tu as fait, en mots simples

Tu as demandé à Django de **créer le squelette** du site : un dossier de configuration (`config/`) et quatre « apps », chacune avec un rôle.

| App | Son rôle | Ce qu'elle contiendra |
|---|---|---|
| `accounts` | Les personnes | Utilisateurs, rôles (client, agent, admin), inscription |
| `tickets` | Les demandes d'aide | Tickets et leurs messages |
| `faq` | Les questions fréquentes | Questions et réponses |
| `assistant` | L'IA | Le chat et les appels à n8n |

**Pourquoi découper en apps ?** Pour que chaque morceau soit rangé et compréhensible : quand tu cherches « comment marche l'inscription », tu sais que c'est dans `accounts`.

Tu as aussi créé un fichier **`.env`** pour y ranger les valeurs secrètes ou qui changent selon la machine, au lieu de les écrire dans le code.

## Les notions

- **`manage.py`** : le tableau de commandes de ton projet (lancer le serveur, créer la base…).
- **`settings.py`** (dans `config/`) : **le fichier de réglages**. Il dit à Django quelles apps utiliser, où est la base de données, la langue, etc.
- **`.env`** : un fichier texte avec des paires `NOM=valeur`. Il n'est **jamais** envoyé sur GitHub.
- **`DEBUG`** : mode « développement » (pages d'erreur détaillées). Il doit être **actif sur ton PC** et **coupé en production** (sinon, n'importe qui peut lire tes erreurs).
- **`SECRET_KEY`** : une longue chaîne aléatoire que Django utilise pour signer les sessions. Si elle fuite, la sécurité tombe.

## ⚠️ Ce que j'ai trouvé dans ton projet (à corriger)

J'ai lu ton `settings.py`. Il y a **4 erreurs** qui feraient planter l'app au premier lancement. Rien de grave, voici lesquelles et pourquoi.

| # | Ligne | Ce qu'il y a | Le problème | Ce qu'il faut |
|---|---|---|---|---|
| 1 | `SECRET_KEY` | `os.environ("DJANGO_SECRET_KEY")` | `os.environ` est un **dictionnaire**, pas une fonction : on le lit avec des **crochets** | `os.environ["DJANGO_SECRET_KEY"]` |
| 2 | `DEBUG` | `... == "0"` | La condition est **inversée** : avec `DJANGO_DEBUG=1` tu obtiens `DEBUG=False` | `== "1"` |
| 3 | `INSTALLED_APPS` | `"faqs"` | Ton app s'appelle **`faq`** (sans s) : Django ne trouvera pas `faqs` | `"faq"` |
| 4 | `TIME_ZONE` | `'Europe/brussels'` | Le nom doit s'écrire exactement `Europe/Brussels` (majuscule) | `'Europe/Brussels'` |

Petites remarques (pas des erreurs) :
- `LANGUAGE_CODE` et `TIME_ZONE` sont écrits **deux fois** (lignes 24-25 et 103-105) : garde une seule version, sinon tu ne sais plus laquelle compte.
- `from pathlib import Path` est écrit **deux fois** : supprime le doublon.
- Tu as nommé `N8N_API_URL`, mais le cours utilisera **`N8N_API_KEY`** (la clé secrète qui protège ton webhook). On gardera `N8N_API_KEY`.

## ⚠️ Deux autres choses à corriger

### A. Où est ton code ?

Ton code est dans `E:\projets\helpdesk\cours-projet\code-projet\` : donc **dans** le dossier des cours.

Problème : ton dépôt Git est à la racine `E:\projets\helpdesk`. Tout ce qui est dedans, **cours compris**, partirait sur GitHub avec ton code. Et chaque fois que tu mets à jour les cours, Git verrait des modifications.

Solution : **remonter le code à la racine** du projet, et dire à Git d'ignorer `cours-projet`.

### B. Ton `requirements.txt` est pollué

Il liste plus de 100 paquets (autogen, fastapi, anthropic, azure…). Il a été généré avec le Python **global** de ton PC. Dans ce fichier, on doit trouver **seulement** ce que ce projet utilise. Sinon, la CI GitHub (chapitre 12) et ton futur serveur essaieront d'installer tout ça pour rien.

## Étapes de correction

1. **Ferme VS Code** (pour éviter que des fichiers soient verrouillés), puis ouvre PowerShell dans `E:\projets\helpdesk`.
2. **Déplacer le code** à la racine (commande dans la section Code).
3. **Rouvre** `E:\projets\helpdesk` dans VS Code, accepte « Trust ».
4. **Corrige `settings.py`** avec le tableau ci-dessus. Supprime aussi les doublons.
5. **Génère une vraie clé secrète** et mets-la dans `.env`.
6. **Recrée `requirements.txt`** proprement, avec le venv activé.
7. **Ajoute `.env.example`** (un modèle de `.env` sans les secrets), pour que le projet soit compréhensible sur GitHub.
8. **Complète `.gitignore`**.
9. **Teste** : `python manage.py check`.
10. **Commit** sur une branche, puis Pull Request.

## Comment savoir que ça marche

- `python manage.py check` affiche : `System check identified no issues (0 silenced).`
- `python manage.py runserver` puis http://127.0.0.1:8000 : la page de bienvenue de Django (la fusée)
- `git status` ne montre pas `.env`
- `requirements.txt` fait quelques lignes, pas 5 000 caractères

## Le code

### 1. Déplacer le code à la racine (PowerShell, dans `E:\projets\helpdesk`)

```powershell
Get-ChildItem cours-projet\code-projet -Force | Move-Item -Destination .
Remove-Item cours-projet\code-projet
```

*Ce que ça fait :* la première commande prend **tout** ce qui est dans `code-projet` (même `.env`) et le déplace dans le dossier courant. La deuxième supprime le dossier maintenant vide. Après ça, tu dois voir `manage.py` à côté de `.venv`.

### 2. Générer une clé secrète

```powershell
python -c "from django.core.management.utils import get_random_secret_key as k; print(k())"
```

*Ce que ça fait :* demande à Django de fabriquer une longue valeur aléatoire. Copie-la dans ton `.env`, **sans guillemets**.

### 3. Le fichier `.env`

```env
DJANGO_SECRET_KEY=colle-ici-la-valeur-generee
DJANGO_DEBUG=1
DJANGO_ALLOWED_HOSTS=127.0.0.1,localhost
N8N_WEBHOOK_URL=
N8N_API_KEY=
```

*Explication :* `DJANGO_DEBUG=1` active le mode développement. Les deux lignes `N8N_...` restent vides pour l'instant (chapitre 08).

### 4. Le début corrigé de `config/settings.py`

```python
import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

SECRET_KEY = os.environ["DJANGO_SECRET_KEY"]
DEBUG = os.getenv("DJANGO_DEBUG", "0") == "1"
ALLOWED_HOSTS = [h for h in os.getenv("DJANGO_ALLOWED_HOSTS", "").split(",") if h]

N8N_WEBHOOK_URL = os.getenv("N8N_WEBHOOK_URL", "")
N8N_API_KEY = os.getenv("N8N_API_KEY", "")
```

*Explication ligne par ligne :*
- `BASE_DIR` : le chemin du dossier du projet (là où est `manage.py`).
- `load_dotenv(...)` : lit ton fichier `.env` et met ses valeurs à disposition.
- `os.environ["..."]` : lit une valeur et **plante clairement si elle manque** (voulu : mieux vaut une erreur nette qu'un site mal configuré).
- `os.getenv("DJANGO_DEBUG", "0") == "1"` : lit la valeur ; si absente, utilise `"0"` ; le résultat est `True` seulement si la valeur est exactement `"1"`. **Par défaut, DEBUG est donc coupé** : plus sûr.
- `ALLOWED_HOSTS` : transforme `"127.0.0.1,localhost"` en liste `["127.0.0.1", "localhost"]`.

### 5. Les apps et la langue (même fichier)

```python
INSTALLED_APPS = [
    # ... les apps Django par défaut (admin, auth, ...) ...
    "accounts",
    "tickets",
    "faq",
    "assistant",
]

LANGUAGE_CODE = "fr-be"
TIME_ZONE = "Europe/Brussels"
```

*Explication :* `INSTALLED_APPS` est la liste des morceaux que Django doit charger : s'il n'est pas dedans, Django ignore l'app. Garde une seule fois `LANGUAGE_CODE` et `TIME_ZONE`.

### 6. Recréer `requirements.txt` proprement

Avec `(.venv)` visible :

```powershell
python -m pip install django python-dotenv requests
python -m pip freeze | Out-File -Encoding utf8 requirements.txt
```

*Explication :* `pip freeze` liste ce qui est installé **dans le venv** (donc seulement Django, dotenv, requests et leurs dépendances). `Out-File -Encoding utf8` écrit le fichier dans un format que tout le monde lit. Le résultat devrait tenir en une dizaine de lignes.

### 7. `.env.example` (commité, sans secret)

```env
DJANGO_SECRET_KEY=
DJANGO_DEBUG=1
DJANGO_ALLOWED_HOSTS=127.0.0.1,localhost
N8N_WEBHOOK_URL=
N8N_API_KEY=
```

### 8. Compléter `.gitignore`

Ajoute à la fin :

```
cours-projet/
data.json
.vscode/
```

*Explication :* Git ignorera les cours, un futur export de données, et tes réglages VS Code personnels.

### 9. Si `cours-projet` a déjà été commité

Vérifie avec `git status`. S'il apparaît comme suivi, dis à Git de l'oublier **sans supprimer les fichiers** :

```powershell
git rm -r --cached cours-projet
```

## Commit

```powershell
git switch -c feature/ch03-projet-django
git add .
git status
git commit -m "feat: projet Django, apps et configuration par variables d'environnement"
git push -u origin feature/ch03-projet-django
```

Avant `git commit`, relis `git status` : `.env` **ne doit pas** apparaître.
