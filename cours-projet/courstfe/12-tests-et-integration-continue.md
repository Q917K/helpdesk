# Chapitre 12 : Tests et intégration continue (GitHub Actions)

## Ce qu'on va faire (en mots simples)

Un **test automatique** est un petit programme qui vérifie que ton code fait ce que tu crois. Quand tu modifies quelque chose, tu relances les tests : s'ils passent, tu n'as (probablement) rien cassé.

Ensuite on demande à **GitHub** de lancer les tests **tout seul** à chaque Pull Request : c'est l'**intégration continue** (CI). Tu ne peux plus fusionner du code cassé par inattention.

## Les notions

### Ce qu'on teste en priorité
Pas tout. Les choses où une erreur **fait mal** :
1. **Les droits** : un client ne voit jamais le ticket d'un autre
2. **Le chat** : il gère bien une panne de n8n
3. **Les services** : `search_faq`, `ask_agent` (réponse mal formée)

### La base de test
Django crée une **base temporaire vide** pour chaque lancement de tests, puis la supprime. Tes vraies données ne risquent rien.

### Un test, concrètement
Une **classe** qui hérite de `TestCase`, avec des **méthodes** dont le nom commence par `test_`. Dans chacune :
1. **préparer** (créer des utilisateurs, des tickets)
2. **agir** (appeler une page)
3. **vérifier** (`assertEqual`, `assertContains`…)

### Le « mock » : un faux n8n
Les tests ne doivent **jamais** appeler le vrai n8n (lent, payant, imprévisible). On le **remplace par un faux** qui renvoie ce qu'on veut :

```python
with patch("assistant.views.ask_agent") as faux:
    faux.return_value = {"reply": "Bonjour", "escalate": False}
```
Le `patch` dit : « **dans ce bloc**, quand le code appelle `ask_agent`, utilise `faux` à la place ». Important : on patche `assistant.views.ask_agent` (l'endroit où elle est **utilisée**), pas l'endroit où elle est définie.

### La CI : un fichier YAML
`.github/workflows/ci.yml` décrit une **liste d'instructions** que GitHub exécute sur un ordinateur virtuel : installer Python, installer les dépendances, lancer les tests.

## Étapes

1. **Branche** : `git switch -c feature/ch12-tests`
2. **Écrire les tests** des droits (tickets), du chat (panne n8n) et de la FAQ.
3. **Les lancer** : `python manage.py test`
4. **Créer le workflow GitHub Actions**.
5. **Pousser** la branche, ouvrir une PR, regarder la CI tourner.
6. **Protéger `main`** : GitHub → *Settings → Branches* → règle exigeant que la CI passe avant de fusionner.

## Comment savoir que ça marche

- `python manage.py test` affiche `OK`
- **Casse volontairement** une règle de droits (par exemple, retire le `filter(author=...)`) : un test **doit échouer**. Si aucun test n'échoue, il ne protège rien.
- Sur GitHub, ta PR affiche une coche verte (ou une croix rouge si tu as cassé quelque chose)

## À toi de jouer

Écris un test qui vérifie qu'un **utilisateur non connecté** qui demande `/tickets/` est **redirigé** vers la connexion (statut 302).

## Le code

### `tickets/tests.py`

```python
from django.test import TestCase
from django.urls import reverse

from accounts.models import User
from .models import Ticket


class TicketPermissionTests(TestCase):
    def setUp(self):
        self.alice = User.objects.create_user("alice", password="pw-test-123")
        self.bob = User.objects.create_user("bob", password="pw-test-123")
        self.agent = User.objects.create_user("agent", password="pw-test-123", role=User.Role.AGENT)
        self.ticket = Ticket.objects.create(title="Test", description="...", author=self.alice)

    def test_owner_can_see_ticket(self):
        self.client.login(username="alice", password="pw-test-123")
        r = self.client.get(reverse("ticket_detail", args=[self.ticket.pk]))
        self.assertEqual(r.status_code, 200)

    def test_other_client_gets_404(self):
        self.client.login(username="bob", password="pw-test-123")
        r = self.client.get(reverse("ticket_detail", args=[self.ticket.pk]))
        self.assertEqual(r.status_code, 404)

    def test_agent_can_see_any_ticket(self):
        self.client.login(username="agent", password="pw-test-123")
        r = self.client.get(reverse("ticket_detail", args=[self.ticket.pk]))
        self.assertEqual(r.status_code, 200)

    def test_client_cannot_change_status(self):
        self.client.login(username="alice", password="pw-test-123")
        r = self.client.post(reverse("ticket_change_status", args=[self.ticket.pk]), {"status": "closed"})
        self.assertEqual(r.status_code, 403)

    def test_anonymous_is_redirected(self):
        r = self.client.get(reverse("ticket_list"))
        self.assertEqual(r.status_code, 302)
```

*Explication :*
- `setUp` s'exécute **avant chaque test** : il prépare 3 personnes et un ticket.
- `create_user(...)` crée un utilisateur avec un mot de passe **correctement chiffré**.
- `self.client` est un **navigateur factice** fourni par Django ; `login` le connecte.
- `reverse("ticket_detail", args=[...])` construit l'adresse à partir du **nom** de l'URL.
- `assertEqual(a, b)` : le test échoue si `a` et `b` diffèrent.

### `assistant/tests.py`

```python
import json
from unittest.mock import patch

from django.test import TestCase
from django.urls import reverse

from accounts.models import User
from .services.n8n import N8nError


class ChatTests(TestCase):
    def setUp(self):
        User.objects.create_user("alice", password="pw-test-123")
        self.client.login(username="alice", password="pw-test-123")

    def _ask(self, text):
        return self.client.post(
            reverse("chat_ask"), data=json.dumps({"message": text}),
            content_type="application/json",
        )

    @patch("assistant.views.ask_agent")
    def test_normal_reply(self, fake):
        fake.return_value = {"reply": "Bonjour", "escalate": False}
        data = self._ask("Salut").json()
        self.assertEqual(data["reply"], "Bonjour")
        self.assertIsNone(data["ticket_url"])

    @patch("assistant.views.ask_agent")
    def test_escalation_gives_ticket_url(self, fake):
        fake.return_value = {"reply": "Je ne sais pas", "escalate": True}
        data = self._ask("Question étrange").json()
        self.assertIn("/tickets/new/", data["ticket_url"])

    @patch("assistant.views.ask_agent", side_effect=N8nError("panne"))
    def test_n8n_down_does_not_crash(self, fake):
        r = self._ask("Salut")
        self.assertEqual(r.status_code, 200)
        self.assertTrue(r.json()["escalate"])

    def test_empty_message_rejected(self):
        self.assertEqual(self._ask("").status_code, 400)
```

*Explication :*
- `@patch(...)` sur une méthode de test : le faux est passé en paramètre (`fake`).
- `side_effect=N8nError(...)` : le faux **lève une erreur** au lieu de répondre → on simule une panne.
- `_ask` est une petite fonction d'aide pour ne pas répéter le code.

### `faq/tests.py`

```python
from django.test import TestCase
from .models import FAQEntry
from .services import search_faq


class SearchFaqTests(TestCase):
    def setUp(self):
        FAQEntry.objects.create(question="Mot de passe oublié ?", answer="Cliquez sur le lien.")
        FAQEntry.objects.create(question="Horaires", answer="9h-17h.", is_published=False)

    def test_finds_published_entry(self):
        self.assertEqual(len(search_faq("mot de passe")), 1)

    def test_ignores_unpublished(self):
        self.assertEqual(len(search_faq("horaires")), 0)

    def test_no_match_returns_empty(self):
        self.assertEqual(len(search_faq("zzzzzz")), 0)
```

### Lancer les tests

```powershell
python manage.py test
```

### `.github/workflows/ci.yml`

```yaml
name: CI

on:
  pull_request:
  push:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
          cache: pip
      - run: python -m pip install -r requirements.txt
      - run: python manage.py check
      - run: python manage.py test
        env:
          DJANGO_SECRET_KEY: secret-uniquement-pour-la-ci
          DJANGO_DEBUG: "0"
```

*Explication :*
- `on:` : **quand** lancer (à chaque PR, et à chaque envoi sur `main`)
- `runs-on: ubuntu-latest` : l'ordinateur virtuel (Linux)
- `checkout` : récupère ton code
- `setup-python` : installe Python (mets **la même version** que sur ton PC si possible ; adapte `3.12`)
- `env:` : les variables d'environnement. La clé secrète ici est **factice** (la CI n'a pas ton `.env`)
- Si une étape échoue, la CI devient **rouge**

*Attention :* si ton `requirements.txt` est encore « pollué » (chapitre 03), la CI essaiera d'installer des dizaines de paquets inutiles, et échouera probablement. **Régénère-le d'abord.**

## Commit

```powershell
git add .
git commit -m "test: droits des tickets, chat et FAQ ; CI GitHub Actions"
git push -u origin feature/ch12-tests
```
