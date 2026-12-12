# Chapitre 02 : Git et GitHub

## Objectif

Mettre le projet sous Git, le publier sur GitHub, et adopter un flux de travail propre : une branche par fonctionnalité, Pull Request, `main` toujours fonctionnel.

## Concepts

| Mot | Sens |
|---|---|
| **Dépôt (repo)** | Le projet + tout son historique |
| **Commit** | Une photo du projet à un instant, avec un message |
| **Branche** | Une ligne de travail parallèle (ex. `feature/ch05-auth`) |
| **Remote / origin** | Le dépôt distant sur GitHub |
| **Pull Request (PR)** | Demande de fusionner une branche dans `main`, avec relecture |
| **`.gitignore`** | Fichiers que Git ne doit jamais suivre |

**Règle d'or** : ne commite jamais de secret (clés API, mots de passe, `.env`).

## Étapes

### 1. Configurer Git (une seule fois sur la machine)

```powershell
git config --global user.name "Ton Nom"
git config --global user.email "ton@email.com"
git config --global init.defaultBranch main
```

### 2. Initialiser le dépôt

Dans `G:\projets\helpdesk` :

```powershell
git init
```

### 3. Créer `.gitignore` **avant** le premier commit

```gitignore
.venv/
__pycache__/
*.pyc
db.sqlite3
.env
staticfiles/
.vscode/
data.json
```

(`.vscode/` : retire cette ligne si tu veux partager tes réglages.)

### 4. Premier commit

```powershell
git add .
git status          # vérifie que .venv, .env et db.sqlite3 n'apparaissent PAS
git commit -m "chore: initial commit"
```

### 5. Créer le dépôt GitHub et pousser

Option A, avec GitHub CLI (`gh`) :

```powershell
gh auth login
gh repo create helpdesk --private --source . --remote origin --push
```

Option B, via le site : crée un repo vide `helpdesk` (sans README), puis :

```powershell
git remote add origin https://github.com/TON-COMPTE/helpdesk.git
git push -u origin main
```

Choisis **privé** tant que le projet n'est pas prêt.

### 6. Le flux de travail par chapitre

```powershell
git switch -c feature/ch03-projet-django      # nouvelle branche
# ... tu codes ...
git add .
git commit -m "feat: création du projet Django"
git push -u origin feature/ch03-projet-django
```

Puis sur GitHub (ou via l'extension VS Code) : **Open Pull Request**, relis tes changements, **Merge**. Ensuite :

```powershell
git switch main
git pull
```

### 7. Convention de messages de commit

```
feat: nouvelle fonctionnalité
fix: correction de bug
docs: documentation
test: ajout de tests
chore: outillage, config
refactor: réécriture sans changer le comportement
```

Un message = une idée, au présent, court (`feat: ajout du modèle Ticket`).

### 8. Protéger `main` (GitHub > Settings > Branches)

Ajoute une règle sur `main` : exiger une Pull Request avant de fusionner. Au chapitre 12, tu ajouteras « les tests doivent passer ».

### 9. Si tu as commité un secret par erreur

1. **Révoque / régénère le secret** immédiatement (c'est la seule vraie solution : l'historique Git garde tout)
2. Retire-le du code, ajoute le fichier à `.gitignore`
3. Réécrire l'historique est possible mais secondaire : considère le secret comme compromis

## Points de contrôle

- [ ] `git log --oneline` montre ton commit
- [ ] Le repo existe sur GitHub, sans `.venv` ni `.env`
- [ ] Tu sais créer une branche, pousser, ouvrir une PR

## À toi de jouer

1. Crée un fichier `README.md` sur une branche `docs/readme`, pousse-la, fais une PR et fusionne-la.
2. Crée volontairement un fichier `.env` avec `TEST=1` : vérifie qu'il n'apparaît pas dans `git status`.
3. Active l'extension **GitHub Pull Requests** dans VS Code et retrouve ta PR dedans.

## Commit

```
chore: initial commit
docs: ajout du README
```
