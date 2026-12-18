# Chapitre 01 : Environnement (Python, venv, VS Code) — ✅ fait

## Ce que tu as fait, en mots simples

Tu as préparé ton **atelier** : Python installé, un **environnement virtuel** (`.venv`) et VS Code réglé pour l'utiliser.

## Pourquoi un environnement virtuel ?

Imagine que Python est une boîte à outils partagée par tous tes projets. Si un projet a besoin de la version 5 d'un outil et un autre de la version 6, ça se bat. Le **venv** est **une boîte à outils personnelle pour ce projet seul** : ce que tu y installes ne touche pas le reste de ton PC.

Conséquence : **à chaque fois que tu ouvres un terminal, vérifie que `(.venv)` apparaît** au début de la ligne. Sinon, tu travailles avec la boîte globale, et c'est exactement ce qui t'a causé des soucis pendant l'installation.

## Les 3 règles à retenir

1. **Toujours** `(.venv)` visible avant de lancer une commande Python.
2. Installer avec **`python -m pip install ...`** (et jamais juste `pip install`) : ça garantit qu'on utilise le pip **du venv**.
3. Ne jamais interrompre (`Ctrl+C`) une installation ou la création du venv : ça laisse des fichiers à moitié installés.

## Pour vérifier que tout va bien

Dans le terminal de VS Code, dossier `E:\projets\helpdesk` :

```powershell
.venv\Scripts\Activate.ps1      # active le venv (si (.venv) n'est pas déjà affiché)
python -m pip list              # liste les paquets du venv
python -m django --version      # doit afficher une version de Django
```

`pip list` dans le venv doit montrer **peu** de paquets (Django, python-dotenv, requests et leurs dépendances), pas des dizaines.

## Un point à corriger dans ton projet

Ton `requirements.txt` fait plus de 5 000 caractères et contient des paquets sans rapport avec le projet (autogen, fastapi, anthropic, azure…). Cela veut dire qu'il a été généré avec ton **Python global** et non avec le venv. On le corrige au chapitre 03.

## Extensions VS Code utiles

| Extension | À quoi elle sert |
|---|---|
| Python (Microsoft) | Comprendre ton code, l'exécuter, le déboguer |
| Django | Colorer les templates HTML Django |
| SQLite Viewer | Ouvrir `db.sqlite3` et voir les tables |
| GitHub Pull Requests | Gérer tes Pull Requests dans VS Code |
| Thunder Client | Tester des adresses web et des webhooks |

## Si VS Code ne trouve pas ton venv

1. `Ctrl+Shift+P` → **Python: Select Interpreter**
2. Choisis celui dont le chemin finit par `.venv\Scripts\python.exe`
3. Dans VS Code, accepte « Trust this folder » (sinon les extensions sont bridées)

## Code à garder : réglages VS Code

Ton fichier `.vscode/settings.json` existe déjà. Tu peux t'assurer qu'il contient :

```json
{
  "python.defaultInterpreterPath": "${workspaceFolder}\\.venv\\Scripts\\python.exe",
  "files.eol": "\n"
}
```

- La première ligne dit à VS Code d'utiliser le Python du venv.
- La deuxième évite que Windows ajoute des fins de ligne différentes de celles de Git (ça crée des « modifications » fantômes).
