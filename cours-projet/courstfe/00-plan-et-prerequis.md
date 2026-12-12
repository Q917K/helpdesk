# Cours : construire une app web Helpdesk avec Django, n8n et GitHub

Un cours pas à pas, chapitre par chapitre. Tu construis toi-même l'app : le cours donne uniquement le code dont tu as besoin à chaque étape, pas l'app complète.

## Ce que tu auras à la fin

Une application helpdesk où :

- des **utilisateurs** s'inscrivent, se connectent et ont un **rôle** (client, agent, admin)
- les clients créent et suivent des **tickets**
- une **FAQ** consultable et administrable
- un **assistant IA** (agent n8n) répond dans un chat, s'appuie sur la FAQ, et peut **escalader en ticket**
- le code est sur **GitHub**, testé automatiquement, prêt à déployer

## Choix techniques (validés)

| Sujet | Choix |
|---|---|
| Langage / framework | Python + **Django** |
| Base de données | **SQLite** au début, puis **PostgreSQL** (chapitre 11) |
| Agent IA | **n8n Cloud** maintenant, **n8n local (Docker)** dans ~2 mois (chapitre 14) |
| Éditeur | VS Code (Windows, PowerShell) |
| Versioning | Git + GitHub (branche par chapitre, Pull Request, CI) |

## Prérequis

- Bases de Python (fonctions, classes, dictionnaires)
- Un peu de SQL (SELECT, INSERT, UPDATE, DELETE, JOIN)
- Idéalement avoir vu le cours Django IBM (modèles, vues, templates, admin) : on le **réutilise**, sans tout réexpliquer

## Plan

| # | Chapitre | Tu apprends à… |
|---|---|---|
| 01 | Environnement VS Code et Python | Installer, créer l'environnement virtuel, régler VS Code |
| 02 | Git et GitHub | Dépôt, `.gitignore`, branches, Pull Request, secrets |
| 03 | Projet Django et configuration | Structure du projet, apps, variables d'environnement |
| 04 | Modèles et base de données | Concevoir les tables, migrations, lien avec le SQL |
| 05 | Utilisateurs, authentification, rôles | Inscription, connexion, permissions |
| 06 | Tickets | CRUD, filtrage par rôle, messages, statuts |
| 07 | FAQ | Modèle, recherche, administration |
| 08 | Agent n8n (Cloud) | Webhook, AI Agent, réponse structurée |
| 09 | Relier Django à n8n | Service d'appel, sécurité, gestion d'erreurs |
| 10 | Chat assistant et escalade | Interface chat, historique, créer un ticket depuis le chat |
| 11 | Passer à PostgreSQL | Migrer SQLite → PostgreSQL |
| 12 | Tests et intégration continue | Tests Django, mock de n8n, GitHub Actions |
| 13 | Sécurité et déploiement | Réglages de production, secrets, hébergement |
| 14 | Passer n8n en local | Docker, versionner les workflows, bascule sans casser l'app |

## Comment suivre chaque chapitre

Chaque chapitre contient : **Objectif**, **Concepts**, **Étapes**, **Points de contrôle** (comment vérifier que ça marche), **À toi de jouer** (exercices) et **Commit** (message à utiliser).

Règle de travail : **une branche Git par chapitre** (`feature/ch05-auth`), un commit à chaque étape qui marche, puis une Pull Request vers `main`.

## Hypothèses que j'ai faites (à corriger si besoin)

- Tu travailles sous **Windows** avec PowerShell
- Python **3.12 ou plus récent**, Django **5.x**
- Le helpdesk est **interne ou client unique** (pas multi-entreprises)
- L'agent n8n utilise un modèle de langage via un nœud de chat de n8n (OpenAI, Anthropic, etc.) ; le choix du modèle est libre
- Les pages sont rendues par **templates Django** + Bootstrap, avec un peu de JavaScript pour le chat (pas de framework front)

## Si tu bloques

1. Lis le message d'erreur en entier (la dernière ligne dit souvent tout)
2. Compare avec les points de contrôle du chapitre
3. `git status` et `git diff` pour voir ce que tu as changé
4. Reviens au dernier commit qui marchait : `git restore .` (attention, annule tes modifications non commitées)
