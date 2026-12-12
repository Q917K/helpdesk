# Chapitre 02 : Git et GitHub — ✅ fait

## Ce que tu as fait, en mots simples

Tu as mis ton projet sous **Git** : un outil qui **enregistre l'historique** de ton code. Chaque `commit` est comme une sauvegarde nommée. Tu peux revenir en arrière, comparer, et travailler sans peur de tout casser. **GitHub** est le site où tu stockes une copie en ligne.

## L'idée centrale : les branches

Pense à un **document partagé** :
- `main` est la **version propre** qui fonctionne
- une **branche** est une **copie de travail** où tu essaies des choses
- quand ça marche, tu **fusionnes** la branche dans `main` (via une *Pull Request*)

Pourquoi ne pas coder directement dans `main` ? Parce qu'au premier bug, plus aucune version propre à laquelle revenir.

**Ton rythme pour la suite du cours : une branche par chapitre**, par exemple `feature/ch04-modeles`.

## Les commandes à connaître

| Commande | Ce qu'elle fait |
|---|---|
| `git status` | Montre ce qui a changé |
| `git switch -c feature/ch04-modeles` | Crée une branche et s'y place |
| `git add .` | Prépare **tous** les changements pour le commit |
| `git commit -m "feat: ajout des modèles"` | Enregistre la « photo » avec un message |
| `git push -u origin feature/ch04-modeles` | Envoie la branche sur GitHub |
| `git switch main` | Revient sur `main` |
| `git pull` | Récupère les nouveautés de GitHub |

## Les messages de commit

Un bon message dit **ce que le commit apporte**, en une ligne, avec un préfixe :

- `feat:` une nouveauté
- `fix:` une correction
- `docs:` de la documentation
- `chore:` de l'outillage ou de la configuration
- `test:` des tests

## Le `.gitignore` : ce que Git ne doit jamais voir

Le fichier `.gitignore` liste ce qu'on **ne met pas** dans l'historique :

- `.venv/` : énorme et reproductible
- `.env` : **tes secrets** (clés, mots de passe)
- `db.sqlite3` : ta base de données locale (données personnelles)

Si tu commites un secret par erreur, **supprimer le fichier ensuite ne suffit pas** : l'historique le garde. Il faut **changer le secret** (en générer un nouveau).

Ton `.gitignore` actuel est bon, mais il faut y ajouter deux lignes (on le fait au chapitre 03) :

```
cours-projet/
data.json
```

## Les Pull Requests (PR)

Une PR est une **demande de fusion** : « voici ma branche, voulez-vous l'ajouter à `main` ? » Même si tu travailles seul, ça sert à :
- relire tes changements avant de les valider
- garder un historique lisible
- plus tard, **lancer les tests automatiquement** (chapitre 12)

Pour créer une PR : après `git push`, GitHub te propose un bouton vert **« Compare & pull request »**. Tu cliques, tu vérifies, tu cliques **Merge**. Puis en local :

```powershell
git switch main
git pull
```

## Comment savoir que ça marche

- `git log --oneline` montre tes commits
- Ton dépôt est visible sur GitHub **sans** `.venv`, `.env` ni `db.sqlite3`
- `git status` n'affiche pas `.env`

## Code : configuration de départ (déjà fait chez toi)

```powershell
git config --global user.name "Ton Nom"
git config --global user.email "ton@email.com"
git config --global init.defaultBranch main
```

Ces trois lignes disent à Git **qui tu es** (le nom qui apparaît sur tes commits). On les fait une seule fois par ordinateur.
