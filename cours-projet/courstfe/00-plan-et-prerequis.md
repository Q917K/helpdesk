# Cours : construire une app web Helpdesk (Django + n8n + GitHub)

Ce cours t'apprend à construire **toi-même** une application de support client. À chaque étape, je t'explique d'abord **ce qu'on fait et pourquoi**, avec des mots simples. Le code vient **à la fin** de chaque chapitre, avec une explication de ce que fait chaque morceau.

> Si un mot te bloque (classe, migration, webhook…), regarde `annexe-glossaire.md` : tous les termes y sont expliqués simplement.

## Ce que tu auras construit à la fin

Un site web où :

- des personnes **créent un compte** et se connectent
- un **client** peut envoyer une demande d'aide (un **ticket**) et suivre la réponse
- un **agent** (membre du support) voit tous les tickets et y répond
- une **FAQ** (liste de questions/réponses) est consultable
- un **assistant IA** (construit avec n8n) répond aux questions dans un chat, et si l'IA ne sait pas, il propose de créer un ticket
- tout est sur **GitHub**, testé automatiquement, et prêt à être mis en ligne

## Les choix techniques (que tu as validés)

| Sujet | Choix | Pourquoi |
|---|---|---|
| Langage et framework | Python + **Django** | Tu connais Python, et Django fournit déjà utilisateurs, base de données et page d'administration |
| Base de données | **SQLite** au début, **PostgreSQL** plus tard | SQLite ne demande aucune installation ; PostgreSQL est plus solide pour la production |
| Agent IA | **n8n Cloud** maintenant, **n8n local** dans ~2 mois | Tu l'utilises déjà ; l'app ne change pas quand tu bascules |
| Éditeur | VS Code | Déjà installé |
| Versioning | Git + GitHub | Historique, sauvegarde, travail propre |

## Les chapitres

| # | Chapitre | Statut |
|---|---|---|
| 01 | Environnement : Python, venv, VS Code | ✅ fait |
| 02 | Git et GitHub | ✅ fait |
| 03 | Projet Django et configuration | ✅ fait, **avec 4 erreurs à corriger** (voir chapitre 03) |
| 04 | Les modèles : concevoir la base de données | à faire |
| 05 | Utilisateurs et rôles : inscription, connexion | à faire |
| 06 | Les tickets | à faire |
| 07 | La FAQ | à faire |
| 08 | L'agent n8n (Cloud) | à faire |
| 09 | Relier Django à n8n | à faire |
| 10 | Le chat et la création de ticket | à faire |
| 11 | Passer à PostgreSQL | à faire |
| 12 | Tests et GitHub Actions | à faire |
| 13 | Sécurité et mise en ligne | à faire |
| 14 | n8n en local (Docker) | à faire |

## Comment travailler

1. Lis tout le chapitre avant de coder : d'abord **« Ce qu'on va faire »**, puis **« Les notions »**.
2. Fais les **étapes** dans l'ordre. Chaque étape dit *quoi* faire et *pourquoi*.
3. Le **code** est tout en bas : copie-le seulement quand tu as compris à quoi il sert.
4. Vérifie avec **« Comment savoir que ça marche »**.
5. Fais un `commit` Git à la fin (le message est donné).

Règle d'or de Git : **une branche par chapitre**, puis tu fusionnes dans `main` quand le chapitre marche.

## Où doit se trouver ton code (important)

Ton code doit vivre **à un seul endroit**, séparé des cours :

```
E:\projets\helpdesk\          ← ton projet (dépôt Git) : manage.py, config/, apps…
G:\cours-projet\              ← les cours (ces fichiers), hors du projet
```

D'après ce que je vois sur ton disque, ton code est actuellement dans `E:\projets\helpdesk\cours-projet\code-projet\`, **à l'intérieur** du dossier des cours. Je t'explique au chapitre 03 pourquoi c'est un problème et comment le déplacer en 2 commandes.

## Hypothèses que j'ai faites (dis-moi si l'une est fausse)

- Tu es sous **Windows**, avec **PowerShell** dans VS Code
- Tu as **Python 3.14** et **Django 6.1** (c'est ce que montre ton `requirements.txt`) ; le code du cours reste valable
- L'app est **pour une seule entreprise** (pas de plusieurs sociétés clientes dans la même base)
- Les pages sont faites avec les **templates Django** et **Bootstrap**, avec un peu de JavaScript pour le chat
- L'agent n8n utilise un modèle de langage de ton choix (OpenAI, Anthropic, etc.)

## Si tu bloques

1. Lis **la dernière ligne** de l'erreur : elle dit presque toujours le vrai problème
2. Compare avec « Comment savoir que ça marche » du chapitre
3. `git status` te montre ce que tu as modifié ; `git diff` le détail
4. Colle-moi l'erreur **complète** : je te dirai quelle ligne corriger
