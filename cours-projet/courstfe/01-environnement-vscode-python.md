# Chapitre 01 : Environnement VS Code et Python

## Objectif

Avoir un poste prêt : Python, Git, VS Code configuré, un dossier de projet avec un environnement virtuel.

## Concepts

- **Environnement virtuel (venv)** : une copie isolée de Python pour ce projet. Les paquets installés ici n'affectent pas le reste de ta machine.
- **requirements.txt** : la liste des paquets du projet, pour que n'importe qui (ou GitHub Actions) puisse les réinstaller.

## Étapes

### 1. Vérifier les outils (PowerShell)

```powershell
py --version        # Python 3.12 ou plus
git --version
code --version
```

Il manque quelque chose ? Python : python.org (cocher « Add to PATH »). Git : git-scm.com. 

### 2. Créer le dossier du projet

Choisis un dossier **hors** de `G:\cours-projet\courstfe` (ce dossier contient les cours, pas ton code) :

```powershell
mkdir G:\projets\helpdesk
cd G:\projets\helpdesk
code .
```

### 3. Créer et activer le venv

Dans le terminal de VS Code (Ctrl+ù ou Terminal > Nouveau terminal) :

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

Si PowerShell refuse (« l'exécution de scripts est désactivée ») :

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

Le terminal affiche `(.venv)` au début de la ligne : c'est bon.

### 4. Dire à VS Code d'utiliser ce venv

`Ctrl+Shift+P` → **Python: Select Interpreter** → choisis celui dans `.venv`.

### 5. Extensions VS Code utiles

| Extension | Pourquoi |
|---|---|
| Python + Pylance | Autocomplétion, erreurs, débogage |
| Django (Baptiste Darthenay) | Coloration des templates `{% %}` |
| GitHub Pull Requests | Gérer PR et issues sans quitter VS Code |
| SQLite Viewer | Ouvrir `db.sqlite3` et voir les tables |
| Thunder Client (ou REST Client) | Tester les URL et webhooks à la main |
| Docker (plus tard, chapitre 11 et 14) | Gérer les conteneurs |

### 6. Réglages recommandés (`.vscode/settings.json`)

```json
{
  "python.defaultInterpreterPath": "${workspaceFolder}\\.venv\\Scripts\\python.exe",
  "editor.formatOnSave": true,
  "files.eol": "\n",
  "[django-html]": { "editor.tabSize": 2 }
}
```

`"files.eol": "\n"` évite les fins de ligne Windows qui polluent Git.

## Points de contrôle

- [ ] `(.venv)` visible dans le terminal
- [ ] `python --version` affiche 3.12+ dans ce terminal
- [ ] VS Code indique `.venv` en bas à droite (interpréteur)

## À toi de jouer

1. Installe une dépendance de test (`pip install requests`), puis `pip list` : vérifie qu'elle apparaît.
2. Désactive le venv (`deactivate`) et relance `pip list` : que remarques-tu ? Pourquoi est-ce utile ?

## Commit

Pas encore de dépôt Git : on le crée au chapitre suivant.
