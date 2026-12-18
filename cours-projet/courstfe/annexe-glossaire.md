# Annexe : glossaire (tous les mots expliqués simplement)

Garde ce fichier ouvert pendant tout le cours.

## Python : ce dont tu as besoin pour Django

### Une classe et un objet
Une **classe** est un **plan de construction**. Un **objet** est ce qu'on construit avec le plan.

Exemple : le plan « Voiture » dit « une voiture a une couleur et une marque ». Ta voiture rouge Renault est un **objet** créé à partir de ce plan.

```python
class Voiture:                 # le plan
    couleur = "rouge"

ma_voiture = Voiture()         # l'objet (on dit : une « instance »)
print(ma_voiture.couleur)      # rouge
```

Dans Django : une classe `Ticket` est le plan d'un ticket ; chaque ticket réel est un objet. **Chaque classe `Model` devient une table** dans la base ; chaque objet devient une **ligne**.

### Un attribut
Une **information rangée dans un objet**. `ma_voiture.couleur` : `couleur` est un attribut. Dans un modèle Django, les attributs sont les **colonnes**.

### Une méthode et `self`
Une **méthode** est une fonction qui appartient à une classe. `self` désigne **l'objet lui-même** (« moi »).

```python
class Voiture:
    couleur = "rouge"
    def decrire(self):
        return "Ma voiture est " + self.couleur   # self.couleur = ma propre couleur
```

### L'héritage : `class User(AbstractUser)`
Les parenthèses signifient **« je reprends tout ce que fait AbstractUser, et j'ajoute mes propres choses »**. Comme dire : « je prends la recette de base d'un utilisateur Django, et j'ajoute un champ *rôle* ». Tu n'as pas à réécrire le mot de passe, l'email, etc. : c'est hérité.

### Une classe dans une classe (`class Role` ou `class Meta`)
Une classe peut en contenir une autre, pour **ranger des réglages ou des choix** à l'intérieur.
- `class Meta:` dans un modèle = « réglages du modèle » (par ex. l'ordre d'affichage)
- `class Role(TextChoices):` = « la liste des valeurs autorisées pour le champ rôle »

### Un décorateur (`@property`, `@login_required`)
Une ligne qui commence par `@` et se place **au-dessus d'une fonction** pour lui **ajouter un pouvoir**.
- `@property` : permet d'écrire `user.est_agent` (sans parenthèses) comme si c'était une information, alors que c'est calculé par une fonction.
- `@login_required` : « cette page n'est accessible qu'aux personnes connectées ».

### Un dictionnaire
Des paires **clé → valeur** entre accolades : `{"nom": "Alice", "age": 30}`. On accède à une valeur par sa clé : `d["nom"]`. Le format **JSON** (échange entre Django et n8n) ressemble à un dictionnaire.

### Autres petites choses
- **f-string** : `f"Bonjour {nom}"` insère la valeur de `nom` dans le texte.
- **import** : `from django.db import models` = « va chercher l'outil `models` dans la bibliothèque `django.db` ».
- **None** : « rien », « pas de valeur ».
- **try / except** : « essaie ceci ; si ça plante, fais cela à la place ».

## Django

| Mot | Explication simple |
|---|---|
| **Projet** | Le dossier global (ici `config/`) : réglages et configuration générale |
| **App** | Un morceau du site avec un rôle précis (`accounts`, `tickets`, `faq`, `assistant`) |
| **Modèle** (`models.py`) | La description d'une **table** : ses colonnes et leurs types |
| **Migration** | Un script, généré par Django, qui **crée ou modifie** les tables pour qu'elles correspondent à tes modèles |
| **ORM** | Le traducteur : tu écris du Python (`Ticket.objects.filter(...)`), Django écrit le SQL |
| **QuerySet** | Le résultat d'une recherche dans la base (une liste de lignes) |
| **Vue** (`views.py`) | Une fonction qui **reçoit une demande** du navigateur et **renvoie une réponse** (page, texte, JSON) |
| **Template** | Un fichier HTML avec des « trous » que Django remplit avec des données |
| **URL** (`urls.py`) | Le **plan de routage** : « telle adresse → telle vue » |
| **Formulaire** (`forms.py`) | Décrit les champs à saisir et **vérifie** ce que l'utilisateur envoie |
| **Middleware** | Une étape automatique par laquelle passe chaque demande (sécurité, sessions…) |
| **Session** | La mémoire du serveur pour savoir qui est connecté |
| **CSRF** | Une protection : un jeton secret dans chaque formulaire, pour empêcher un autre site de faire agir ton navigateur à ton insu |
| **Admin Django** | Un back-office généré automatiquement pour gérer les données |
| **settings.py** | Le fichier de réglages du projet |
| **manage.py** | Le « tableau de commandes » : `runserver`, `migrate`, `createsuperuser`… |
| **Superuser** | Le compte administrateur qui peut tout faire |

## Web et API

| Mot | Explication simple |
|---|---|
| **HTTP** | Le langage entre ton navigateur et un serveur |
| **GET / POST** | GET = « donne-moi une page » ; POST = « voici des données à enregistrer » |
| **Code de statut** | 200 = OK ; 302 = redirection ; 403 = interdit ; 404 = introuvable ; 429 = trop de demandes ; 500 = erreur du serveur |
| **JSON** | Un format texte pour échanger des données : `{"reply": "Bonjour", "escalate": false}` |
| **API** | Une porte d'entrée pour qu'un programme parle à un autre |
| **Webhook** | Une adresse web qui **déclenche une action** quand on l'appelle (ici, ton workflow n8n) |
| **Timeout** | Le temps maximum d'attente d'une réponse, au-delà on abandonne |
| **Variable d'environnement** | Une valeur (secret, adresse…) rangée **hors du code**, dans le fichier `.env` |

## SQL et base de données

| Mot | Explication simple |
|---|---|
| **Table / colonne / ligne** | Comme un tableau Excel : colonnes = champs, lignes = enregistrements |
| **Clé primaire** | L'identifiant unique d'une ligne (`id`) |
| **Clé étrangère** (`ForeignKey`) | Une colonne qui **pointe vers une ligne d'une autre table** (ex. l'auteur d'un ticket) |
| **JOIN** | Combiner deux tables grâce à une clé étrangère |

Équivalences que tu peux retenir :

| SQL | Django |
|---|---|
| `SELECT * FROM tickets` | `Ticket.objects.all()` |
| `WHERE status='open'` | `.filter(status="open")` |
| `INSERT INTO ...` | `Ticket.objects.create(...)` |
| `UPDATE ... SET` | `ticket.status = "closed"` puis `ticket.save()` |
| `DELETE FROM ...` | `ticket.delete()` |
| `ORDER BY created_at DESC` | `.order_by("-created_at")` |
| `COUNT(*)` | `.count()` |

## Git et GitHub

| Mot | Explication simple |
|---|---|
| **Dépôt (repo)** | Le projet **avec tout son historique** |
| **Commit** | Une « photo » de ton projet à un moment, avec un message |
| **Branche** | Une copie de travail pour essayer sans casser la version principale (`main`) |
| **Push / Pull** | Envoyer vers GitHub / récupérer depuis GitHub |
| **Pull Request (PR)** | Une demande de fusion de ta branche dans `main`, avec relecture |
| **`.gitignore`** | La liste de ce que Git doit **ignorer** (secrets, `.venv`, base de données) |

## n8n

| Mot | Explication simple |
|---|---|
| **Workflow** | Un enchaînement d'étapes (nœuds) |
| **Nœud** | Une étape (recevoir, appeler une IA, répondre…) |
| **AI Agent** | Un nœud qui utilise une IA pour répondre, avec mémoire et outils |
| **Credential** | Un secret stocké dans n8n |
| **Prompt** | Les instructions écrites à l'IA |
| **Prompt injection** | Un utilisateur qui tente de faire désobéir l'IA avec une phrase piégée |
