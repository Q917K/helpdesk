# Chapitre 04 : Les modèles — concevoir la base de données

## Ce qu'on va faire (en mots simples)

Une application a besoin de **ranger des informations** : qui sont les utilisateurs, quels tickets existent, quelles questions sont dans la FAQ. Ce rangement s'appelle la **base de données**.

Une base de données, c'est comme un **classeur Excel** avec plusieurs onglets :
- chaque onglet = une **table** (ex. « tickets »)
- chaque colonne = un **champ** (ex. « titre », « statut »)
- chaque ligne = un **enregistrement** (ex. « le ticket n°12 »)

Dans Django, tu ne dessines pas ces tableaux à la main. Tu **décris chaque tableau avec une classe Python** (un « modèle »), et Django crée les vraies tables à ta place grâce aux **migrations**.

Dans ce chapitre :
1. on décide **quelles tables** il faut et comment elles se relient
2. on écrit un **modèle** par table
3. on demande à Django de **créer les tables**

## Les notions (relis le glossaire si besoin)

### Un modèle = une classe = une table

```python
class Category(models.Model):
    name = models.CharField(max_length=100)
```

Lis-le comme : « Je décris une table `Category`. Elle a une colonne `name`, qui contient du texte de 100 caractères maximum. »

- `class Category(models.Model)` : « je crée un plan nommé Category, basé sur le plan de base de Django pour les tables »
- `name = models.CharField(...)` : « une colonne nommée `name`, de type texte court »

### Les types de colonnes

| Type Django | À quoi il sert |
|---|---|
| `CharField(max_length=...)` | Texte court (titre, nom) |
| `TextField()` | Texte long (description, message) |
| `DateTimeField(auto_now_add=True)` | Date et heure, remplie **automatiquement à la création** |
| `DateTimeField(auto_now=True)` | Date et heure, mise à jour **à chaque modification** |
| `BooleanField(default=True)` | Oui / non |
| `ForeignKey(...)` | Un **lien vers une ligne d'une autre table** |
| `UUIDField` | Un identifiant long et unique, impossible à deviner |

### Les liens entre tables (`ForeignKey`)

Un ticket est écrit **par quelqu'un**. On ne recopie pas le nom de la personne dans chaque ticket : on garde un **lien** vers sa fiche. C'est une `ForeignKey`.

```
Utilisateur 1 ──────< Ticket 1, Ticket 2, Ticket 3
(un utilisateur peut avoir plusieurs tickets ; un ticket a un seul auteur)
```

Deux options importantes d'une `ForeignKey` :
- `on_delete=models.CASCADE` : **si on supprime l'utilisateur, ses tickets sont supprimés aussi**
- `on_delete=models.SET_NULL` (avec `null=True`) : si on supprime la ligne liée, le champ devient **vide** au lieu de tout supprimer
- `related_name="tickets"` : le **nom pour aller dans l'autre sens** : `user.tickets.all()` donne tous les tickets d'un utilisateur

### Les choix (`choices`)
Pour un champ qui n'a que quelques valeurs possibles (statut : ouvert, en cours, fermé), on les liste dans une petite classe `TextChoices`. Avantage : pas de faute de frappe possible, et Django affiche un menu déroulant dans les formulaires.

### La méthode `__str__`
Elle dit **comment afficher un objet en texte**. Sans elle, l'admin Django affiche « Ticket object (3) » ; avec elle, il affiche le titre.

### La migration
Quand tu modifies un modèle, la base ne le sait pas. Deux commandes :
1. `makemigrations` : Django **compare** tes modèles à l'état précédent et écrit un **script de modification** (dans le dossier `migrations/`)
2. `migrate` : Django **exécute** ce script sur la vraie base

À retenir : **on commite les fichiers de migrations**, mais pas `db.sqlite3`.

## Le plan de la base

| Table | App | Contenu | Liens |
|---|---|---|---|
| User | accounts | Les personnes + leur rôle | — |
| Category | tickets | Thèmes de tickets (Facturation, Technique…) | — |
| Ticket | tickets | Une demande d'aide | → User (auteur), → User (agent assigné), → Category |
| TicketMessage | tickets | Un message dans la discussion d'un ticket | → Ticket, → User |
| FAQEntry | faq | Une question et sa réponse | — |
| ChatSession | assistant | Une conversation avec l'IA | → User |
| ChatMessage | assistant | Un message de cette conversation | → ChatSession |

## ⚠️ Règle essentielle : le modèle User d'abord

Django fournit un utilisateur par défaut. Si tu veux **ajouter un champ « rôle »**, il faut le remplacer par ton propre modèle **avant le tout premier `migrate`**. Après, c'est très pénible à changer.

C'est pour ça que ce chapitre commence par l'utilisateur. Ton projet n'a **pas encore** fait `migrate`, donc tu es au bon moment.

## Étapes

1. **Crée une branche** : `git switch -c feature/ch04-modeles`
2. **Écris le modèle `User`** dans `accounts/models.py` (code plus bas).
3. **Dis à Django de l'utiliser** : ajoute `AUTH_USER_MODEL = "accounts.User"` dans `settings.py`. Sans ça, Django ignore ton modèle.
4. **Écris les autres modèles** : `tickets/models.py`, `faq/models.py`, `assistant/models.py`.
5. **Enregistre-les dans l'admin** pour pouvoir les voir et les modifier sans écrire de pages.
6. **Génère les migrations** : `python manage.py makemigrations`. Lis ce qu'affiche Django : une ligne par table créée.
7. **Crée les tables** : `python manage.py migrate`.
8. **Crée ton compte administrateur** : `python manage.py createsuperuser`.
9. **Lance le serveur** et ouvre http://127.0.0.1:8000/admin pour vérifier.

## Comment savoir que ça marche

- `makemigrations` affiche `Create model User`, `Create model Ticket`, etc.
- `migrate` se termine avec des lignes `OK`
- Un fichier `db.sqlite3` apparaît (il est ignoré par Git)
- Dans `/admin`, tu vois les sections Users, Tickets, Categories, FAQ entries…
- Tu peux créer une catégorie et un ticket à la main depuis l'admin

## À toi de jouer

Ajoute au ticket un champ `due_date` (date limite, facultatif). Fais `makemigrations` : observe qu'**un nouveau fichier de migration** est créé au lieu de modifier l'ancien. C'est ainsi que Django garde l'historique.

## Le code

### `accounts/models.py`

```python
from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    class Role(models.TextChoices):
        CLIENT = "client", "Client"
        AGENT = "agent", "Agent"
        ADMIN = "admin", "Administrateur"

    role = models.CharField(
        max_length=10, choices=Role.choices, default=Role.CLIENT
    )

    @property
    def is_agent(self):
        return self.role in (self.Role.AGENT, self.Role.ADMIN)
```

*Explication ligne par ligne :*
- `class User(AbstractUser)` : « mon utilisateur reprend **tout** l'utilisateur standard de Django (nom, email, mot de passe…) ».
- `class Role(models.TextChoices)` : la liste des rôles autorisés. Chaque ligne = `NOM = "valeur enregistrée", "texte affiché"`.
- `role = models.CharField(... default=Role.CLIENT)` : **la colonne ajoutée**. Un nouvel utilisateur est un client par défaut.
- `@property def is_agent(self)` : un petit raccourci pour écrire `user.is_agent` dans le code et les templates. Il renvoie `True` si le rôle est agent ou admin. `@property` permet de l'écrire **sans parenthèses**, comme une information.

### `config/settings.py` (une ligne à ajouter)

```python
AUTH_USER_MODEL = "accounts.User"
```

*Explication :* « pour les utilisateurs, ne prends pas celui de Django mais le modèle `User` de l'app `accounts` ».

### `tickets/models.py`

```python
from django.conf import settings
from django.db import models


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)

    class Meta:
        verbose_name_plural = "categories"

    def __str__(self):
        return self.name


class Ticket(models.Model):
    class Status(models.TextChoices):
        OPEN = "open", "Ouvert"
        IN_PROGRESS = "in_progress", "En cours"
        CLOSED = "closed", "Fermé"

    class Priority(models.TextChoices):
        LOW = "low", "Basse"
        NORMAL = "normal", "Normale"
        HIGH = "high", "Haute"

    title = models.CharField(max_length=200)
    description = models.TextField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.OPEN)
    priority = models.CharField(max_length=10, choices=Priority.choices, default=Priority.NORMAL)
    category = models.ForeignKey(Category, null=True, blank=True, on_delete=models.SET_NULL)
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="tickets"
    )
    assigned_to = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True,
        on_delete=models.SET_NULL, related_name="assigned_tickets",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"#{self.pk} {self.title}"


class TicketMessage(models.Model):
    ticket = models.ForeignKey(Ticket, on_delete=models.CASCADE, related_name="messages")
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    body = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]
```

*Explication :*
- `settings.AUTH_USER_MODEL` : au lieu d'écrire `User` directement, on le désigne par le réglage. C'est la bonne pratique, ça marche même si tu changes de modèle un jour.
- `null=True, blank=True` : le champ peut être **vide** (en base : `null` ; dans les formulaires : `blank`). Un ticket n'a pas toujours d'agent assigné.
- `class Meta: ordering = ["-created_at"]` : par défaut, **les plus récents d'abord** (le `-` veut dire « décroissant »).
- `unique=True` : deux catégories ne peuvent pas avoir le même nom.
- `f"#{self.pk} {self.title}"` : texte affiché pour un ticket, par ex. `#12 Impossible de me connecter`. `pk` = identifiant.

### `faq/models.py`

```python
from django.db import models


class FAQEntry(models.Model):
    question = models.CharField(max_length=300)
    answer = models.TextField()
    is_published = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "entrée FAQ"
        verbose_name_plural = "entrées FAQ"

    def __str__(self):
        return self.question
```

*Explication :* `is_published` permet de **cacher** une entrée sans la supprimer.

### `assistant/models.py`

```python
import uuid
from django.conf import settings
from django.db import models


class ChatSession(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)


class ChatMessage(models.Model):
    class Sender(models.TextChoices):
        USER = "user", "Utilisateur"
        BOT = "bot", "Assistant"

    session = models.ForeignKey(ChatSession, on_delete=models.CASCADE, related_name="messages")
    sender = models.CharField(max_length=10, choices=Sender.choices)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]
```

*Explication :* l'identifiant de session est un **UUID** (long code aléatoire, ex. `3f2b…`), car il part vers n8n : on ne veut pas qu'on puisse deviner la session d'un autre.

### Enregistrer dans l'admin : `tickets/admin.py`

```python
from django.contrib import admin
from .models import Category, Ticket, TicketMessage

admin.site.register(Category)
admin.site.register(TicketMessage)


@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "status", "priority", "author", "created_at")
    list_filter = ("status", "priority")
    search_fields = ("title", "description")
```

*Explication :* `register` ajoute le modèle à l'admin. `list_display` choisit les colonnes du tableau, `list_filter` ajoute des filtres sur le côté, `search_fields` une barre de recherche. Fais pareil pour `faq/admin.py` (`FAQEntry`) et `assistant/admin.py`.

Pour `accounts/admin.py`, étends l'admin des utilisateurs pour voir le rôle :

```python
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (("Rôle", {"fields": ("role",)}),)
    list_display = ("username", "email", "role", "is_staff")
```

### Les commandes

```powershell
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

## Commit

```powershell
git add .
git commit -m "feat: modèles User, Ticket, FAQ, Chat et admin"
git push -u origin feature/ch04-modeles
```
