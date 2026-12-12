# Chapitre 04 : Modèles et base de données

## Objectif

Concevoir les tables du helpdesk, les écrire en modèles Django, créer la base SQLite et l'explorer en Python **et** en SQL.

## Concepts

- Un **modèle** = une table, un **champ** = une colonne, un **objet** = une ligne (chapitre 2 du cours IBM).
- Une **migration** = un script généré par Django qui crée ou modifie les tables.
- **ForeignKey** = clé étrangère (relation many-to-one) ; c'est elle qui permet les `JOIN`.

## Le schéma à construire

```
User ──< Ticket >── Category
 │         │
 │         └──< TicketMessage
 │
 └──< ChatSession ──< ChatMessage

FAQEntry >── Category
```

Lecture : un utilisateur a plusieurs tickets ; un ticket a plusieurs messages ; une FAQ appartient à une catégorie.

## Étapes

```powershell
git switch -c feature/ch04-modeles
```

### 1. L'utilisateur personnalisé (`accounts/models.py`)

```python
from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    class Role(models.TextChoices):
        CLIENT = "client", "Client"
        AGENT = "agent", "Agent"
        ADMIN = "admin", "Administrateur"

    role = models.CharField(max_length=10, choices=Role.choices, default=Role.CLIENT)

    @property
    def is_staff_member(self):
        return self.role in (self.Role.AGENT, self.Role.ADMIN)
```

Dans `config/settings.py` :

```python
AUTH_USER_MODEL = "accounts.User"
```

> À faire **avant** la toute première migration (sinon il faut repartir d'une base vide).

### 2. Catégories et FAQ (`faq/models.py`)

```python
from django.db import models

class Category(models.Model):
    name = models.CharField(max_length=80, unique=True)

    class Meta:
        verbose_name_plural = "categories"

    def __str__(self):
        return self.name

class FAQEntry(models.Model):
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True)
    question = models.CharField(max_length=255)
    answer = models.TextField()
    is_published = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.question
```

### 3. Tickets (`tickets/models.py`)

```python
from django.conf import settings
from django.db import models
from faq.models import Category

class Ticket(models.Model):
    class Status(models.TextChoices):
        OPEN = "open", "Ouvert"
        IN_PROGRESS = "in_progress", "En cours"
        RESOLVED = "resolved", "Résolu"
        CLOSED = "closed", "Fermé"

    class Priority(models.TextChoices):
        LOW = "low", "Basse"
        NORMAL = "normal", "Normale"
        HIGH = "high", "Haute"

    title = models.CharField(max_length=200)
    description = models.TextField()
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.OPEN)
    priority = models.CharField(max_length=10, choices=Priority.choices, default=Priority.NORMAL)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True)
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="tickets")
    assigned_to = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
                                    null=True, blank=True, related_name="assigned_tickets")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"#{self.pk} {self.title}"

class TicketMessage(models.Model):
    ticket = models.ForeignKey(Ticket, on_delete=models.CASCADE, related_name="messages")
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    content = models.TextField()
    is_internal = models.BooleanField(default=False)   # note visible seulement des agents
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]
```

### 4. Conversations avec l'assistant (`assistant/models.py`)

```python
import uuid
from django.conf import settings
from django.db import models

class ChatSession(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="chat_sessions")
    created_at = models.DateTimeField(auto_now_add=True)

class ChatMessage(models.Model):
    class Sender(models.TextChoices):
        USER = "user", "Utilisateur"
        AI = "ai", "Assistant"

    session = models.ForeignKey(ChatSession, on_delete=models.CASCADE, related_name="messages")
    sender = models.CharField(max_length=4, choices=Sender.choices)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]
```

L'UUID comme identifiant servira aussi de **clé de mémoire** pour l'agent n8n (chapitre 08).

### 5. Migrer

```powershell
python manage.py makemigrations accounts faq tickets assistant
python manage.py migrate
python manage.py createsuperuser
```

Ordre voulu : `accounts` d'abord (les autres en dépendent).

### 6. Voir le SQL généré (lien avec ce que tu connais)

```powershell
python manage.py sqlmigrate tickets 0001
```

Tu verras des `CREATE TABLE "tickets_ticket" (...)` avec les `FOREIGN KEY`. C'est ton SQL, écrit par Django.

### 7. Explorer en Python

```powershell
python manage.py shell
```

```python
from accounts.models import User
from tickets.models import Ticket

u = User.objects.first()
t = Ticket.objects.create(title="Test", description="Ça ne marche pas", author=u)
Ticket.objects.filter(status="open")
u.tickets.all()                       # accès inverse via related_name
Ticket.objects.select_related("author")   # un JOIN au lieu de N requêtes
```

### 8. Explorer en SQL

Ouvre `db.sqlite3` avec l'extension **SQLite Viewer**, ou en terminal :

```sql
SELECT t.id, t.title, u.username
FROM tickets_ticket t
JOIN accounts_user u ON u.id = t.author_id
WHERE t.status = 'open'
ORDER BY t.created_at DESC;
```

## Points de contrôle

- [ ] `python manage.py migrate` passe sans erreur
- [ ] Tu peux créer un ticket dans le shell et le retrouver avec le SQL ci-dessus
- [ ] `db.sqlite3` n'est pas dans Git

## À toi de jouer

1. Écris en SQL, puis avec l'ORM : « le nombre de tickets ouverts par catégorie » (`GROUP BY` ↔ `annotate(Count(...))`).
2. Ajoute un champ `resolved_at` (nullable) à `Ticket` : lance `makemigrations`, lis le fichier de migration généré, puis `migrate`.

## Commit

```
feat: modèles User, Ticket, FAQ, ChatSession et migrations initiales
```

> Les fichiers de migration **se commitent** (ils font partie du projet).
