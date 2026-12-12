# Chapitre 12 : Tests et intégration continue (GitHub Actions)

## Objectif

Écrire les tests qui protègent les règles importantes (permissions, assistant), **sans appeler le vrai n8n**, puis les faire tourner automatiquement sur GitHub à chaque Pull Request.

## Concepts

- **Test automatique** : un code qui vérifie ton code. Il te laisse modifier l'app sans peur de casser l'existant.
- **Mock** : un faux objet qui remplace un vrai service. Ici on **simule n8n** : pas de réseau, pas de coût, résultat prévisible.
- **CI (intégration continue)** : GitHub lance les tests pour chaque PR ; une PR qui échoue ne se fusionne pas.
- Que tester en priorité ? Ce qui est **dangereux si ça casse** : qui voit quoi, qui peut faire quoi.

## Étapes

```powershell
git switch -c feature/ch12-tests-ci
```

### 1. Tests de permissions (`tickets/tests.py`)

```python
from django.test import TestCase
from django.urls import reverse
from accounts.models import User
from .models import Ticket

class TicketPermissionTests(TestCase):
    def setUp(self):
        self.alice = User.objects.create_user("alice", password="x-pass-123")
        self.bob = User.objects.create_user("bob", password="x-pass-123")
        self.agent = User.objects.create_user("agent", password="x-pass-123", role=User.Role.AGENT)
        self.ticket = Ticket.objects.create(title="T", description="d", author=self.alice)

    def test_anonymous_is_redirected_to_login(self):
        r = self.client.get(reverse("ticket_list"))
        self.assertEqual(r.status_code, 302)

    def test_client_cannot_see_other_clients_ticket(self):
        self.client.login(username="bob", password="x-pass-123")
        r = self.client.get(reverse("ticket_detail", args=[self.ticket.pk]))
        self.assertEqual(r.status_code, 404)

    def test_agent_can_see_any_ticket(self):
        self.client.login(username="agent", password="x-pass-123")
        r = self.client.get(reverse("ticket_detail", args=[self.ticket.pk]))
        self.assertEqual(r.status_code, 200)

    def test_client_cannot_change_status(self):
        self.client.login(username="alice", password="x-pass-123")
        r = self.client.post(reverse("ticket_status", args=[self.ticket.pk]), {"status": "closed"})
        self.assertEqual(r.status_code, 403)
        self.ticket.refresh_from_db()
        self.assertEqual(self.ticket.status, "open")
```

### 2. Tests de l'assistant avec un mock (`assistant/tests.py`)

```python
import json
from unittest.mock import patch
from django.test import TestCase
from django.urls import reverse
from accounts.models import User
from .models import ChatSession
from .services.n8n import N8nError

class AskTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("alice", password="x-pass-123")
        self.client.login(username="alice", password="x-pass-123")
        self.session = ChatSession.objects.create(user=self.user)

    def post(self, message):
        return self.client.post(reverse("chat_ask"),
            data=json.dumps({"session_id": str(self.session.id), "message": message}),
            content_type="application/json")

    @patch("assistant.views.ask_agent", return_value={"reply": "Voici la marche à suivre", "escalate": False})
    def test_ok(self, mock_agent):
        r = self.post("Comment faire ?")
        self.assertEqual(r.json()["reply"], "Voici la marche à suivre")
        self.assertEqual(self.session.messages.count(), 2)       # message utilisateur + réponse
        mock_agent.assert_called_once()

    @patch("assistant.views.ask_agent", side_effect=N8nError("panne"))
    def test_n8n_down_falls_back_to_escalation(self, _):
        r = self.post("Bonjour")
        self.assertEqual(r.status_code, 200)
        self.assertTrue(r.json()["escalate"])

    def test_cannot_use_someone_elses_session(self):
        other = User.objects.create_user("bob", password="x-pass-123")
        foreign = ChatSession.objects.create(user=other)
        r = self.client.post(reverse("chat_ask"),
            data=json.dumps({"session_id": str(foreign.id), "message": "salut"}),
            content_type="application/json")
        self.assertEqual(r.status_code, 404)
```

> **Règle du `patch`** : on remplace le nom **là où il est utilisé** (`assistant.views.ask_agent`), pas là où il est défini.

### 3. Lancer les tests

```powershell
python manage.py test
```

Django crée une base de test temporaire et la supprime ensuite : tes vraies données ne sont jamais touchées.

### 4. Le workflow GitHub Actions (`.github/workflows/ci.yml`)

```yaml
name: CI

on:
  push:
    branches: [main]
  pull_request:

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
          cache: pip
      - run: pip install -r requirements.txt
      - run: python manage.py check
      - run: python manage.py test
        env:
          DJANGO_SECRET_KEY: cle-de-test-pas-secrete
          DJANGO_DEBUG: "0"
          DJANGO_ALLOWED_HOSTS: localhost
```

Pas de `DATABASE_URL` : la CI utilise SQLite, très bien pour des tests rapides. (Option avancée : ajouter un service `postgres:16` au job pour tester aussi sur PostgreSQL.)

> La clé ci-dessus est **factice** et propre à la CI. Les vrais secrets, eux, se stockent dans GitHub > Settings > Secrets and variables > Actions, jamais dans le fichier.

### 5. Exiger la CI avant de fusionner

GitHub > Settings > Branches > règle sur `main` > **Require status checks to pass** > coche `test`. Désormais, une PR dont les tests échouent ne peut pas être fusionnée.

### 6. Voir les résultats

Onglet **Actions** du dépôt, ou directement dans la PR (✓ vert / ✗ rouge). Clique sur un échec pour lire le journal.

## Points de contrôle

- [ ] `python manage.py test` : tous les tests passent en local
- [ ] Une PR déclenche le workflow et il passe au vert
- [ ] Casse volontairement une règle (ex. supprime le filtre `author=`) : un test **doit** échouer

## À toi de jouer

1. Écris un test : un client ne voit pas les **notes internes** (`is_internal=True`) dans le détail d'un ticket.
2. Écris un test pour `search_faq` (une entrée non publiée n'est jamais renvoyée).
3. Teste `ask_agent` lui-même avec `unittest.mock.patch("assistant.services.n8n.requests.post")` : réponse valide, réponse sans `reply`, exception réseau.

## Commit

```
test: permissions des tickets, assistant avec n8n simulé, CI GitHub Actions
```
