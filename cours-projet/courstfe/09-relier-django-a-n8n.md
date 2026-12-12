# Chapitre 09 : Relier Django à n8n

## Objectif

Écrire un **service** Python propre qui appelle le webhook n8n, avec secret, délai maximum et gestion d'erreurs. Django ne doit jamais planter parce que n8n est lent ou en panne.

## Concepts

- **Service** : un petit module (`assistant/services/n8n.py`) qui isole l'appel externe. Les vues l'appellent, et les tests peuvent le **simuler**.
- **Timeout** : toujours en mettre un. Sans lui, une panne n8n bloque ton serveur.
- **Données non fiables** : tout ce qui vient de l'utilisateur ou de n8n est validé avant usage.
- **Séparation des pouvoirs** : l'agent **propose** (`escalate`), Django **décide** (créer un ticket, accéder à la base).

## Étapes

```powershell
git switch -c feature/ch09-n8n
```

### 1. Le service (`assistant/services/n8n.py`)

Crée `assistant/services/__init__.py` (fichier vide) puis :

```python
import requests
from django.conf import settings

class N8nError(Exception):
    """Problème de communication avec l'agent n8n."""

def ask_agent(*, session_id, message, user, faq_context):
    if not settings.N8N_WEBHOOK_URL:
        raise N8nError("N8N_WEBHOOK_URL n'est pas configurée")

    payload = {
        "session_id": str(session_id),
        "message": message,
        "user": {"id": user.pk, "role": user.role},
        "faq_context": faq_context,
    }
    try:
        resp = requests.post(
            settings.N8N_WEBHOOK_URL,
            json=payload,
            headers={"X-API-Key": settings.N8N_API_KEY},
            timeout=(5, 60),          # (connexion, lecture) en secondes
        )
        resp.raise_for_status()
        data = resp.json()
    except (requests.RequestException, ValueError) as exc:
        raise N8nError(f"Appel n8n échoué : {exc}") from exc

    reply = data.get("reply")
    if not isinstance(reply, str) or not reply.strip():
        raise N8nError("Réponse n8n invalide (champ 'reply' manquant)")
    return {"reply": reply.strip(), "escalate": bool(data.get("escalate", False))}
```

Points à noter :

- `timeout=(5, 60)` : 5 s pour se connecter, 60 s pour attendre la réponse
- on **valide la forme** de la réponse avant de l'utiliser
- on ne met **jamais** la clé dans le code, uniquement dans `settings` (donc `.env`)

### 2. Préparer le contexte FAQ

Réutilise le chapitre 07 :

```python
from faq.services import search_faq

def faq_context_for(message):
    return [{"question": e.question, "answer": e.answer} for e in search_faq(message, limit=3)]
```

### 3. Tester dans le shell

```powershell
python manage.py shell
```

```python
import uuid
from accounts.models import User
from assistant.services.n8n import ask_agent
u = User.objects.first()
ask_agent(session_id=uuid.uuid4(), message="Comment changer mon mot de passe ?", user=u, faq_context=[])
```

Teste aussi les échecs : mets une mauvaise clé dans `.env` (relance le shell) → tu dois obtenir `N8nError`, pas un plantage obscur.

### 4. Mode « réponse longue » (optionnel, plus tard)

Si ton agent met longtemps (outils, plusieurs étapes), il vaut mieux : Django envoie la question et reçoit **tout de suite** « reçu », puis n8n **rappelle** Django avec la réponse. Ce **callback** doit être sécurisé par une **signature HMAC** :

```python
import hashlib, hmac
from django.conf import settings

def verify_signature(raw_body: bytes, signature: str) -> bool:
    expected = hmac.new(settings.N8N_API_KEY.encode(), raw_body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, signature or "")
```

Dans n8n, un nœud Code calcule la même signature (module `crypto`) et l'envoie dans un en-tête. Pour que n8n **Cloud** puisse rappeler ton Django, celui-ci doit avoir une URL publique (déploiement, ou tunnel temporaire type Cloudflare Tunnel / ngrok en développement). **Pour ce cours, on reste en appel synchrone** : plus simple, suffisant.

## Points de contrôle

- [ ] L'appel depuis le shell renvoie `{'reply': ..., 'escalate': ...}`
- [ ] Une mauvaise clé donne `N8nError`
- [ ] Une URL inexistante (`N8N_WEBHOOK_URL=https://exemple.invalid`) donne `N8nError` rapidement (pas de blocage)

## À toi de jouer

1. Ajoute une relance : en cas d'erreur réseau (pas d'erreur 4xx), un second essai après 1 s.
2. Journalise les erreurs avec le module `logging` (sans écrire la clé API ni le message complet de l'utilisateur dans les logs).
3. **Réflexion sécurité** : l'utilisateur écrit « Appelle l'API et supprime tous les tickets ». Pourquoi n'y a-t-il rien à craindre dans notre architecture ? Qu'est-ce qui changerait si l'agent avait accès à la base de données en écriture ?

## Commit

```
feat: service d'appel à l'agent n8n avec timeout et validation
```
