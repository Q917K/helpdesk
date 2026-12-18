# Chapitre 09 : Relier Django à n8n

## Ce qu'on va faire (en mots simples)

Ton workflow n8n marche tout seul. Maintenant, on écrit **la fonction Python qui l'appelle**. Elle doit :

1. préparer le message (selon le contrat du chapitre 08)
2. l'envoyer à n8n avec la clé secrète
3. **vérifier** que la réponse est correcte
4. ne **jamais faire planter le site** si n8n est lent, en panne, ou renvoie n'importe quoi

Le point 4 est le plus important. Un service externe **tombera en panne** un jour. Ton site doit alors répondre poliment : « L'assistant est indisponible, voulez-vous créer un ticket ? ».

## Les notions

### Une requête HTTP avec `requests`
La bibliothèque `requests` permet à Python d'**appeler une adresse web**.

```python
reponse = requests.post(url, json=donnees, headers=en_tetes, timeout=(5, 60))
```
- `post` : on **envoie** des données
- `json=donnees` : Python transforme ton dictionnaire en JSON
- `headers` : informations jointes (ici la clé secrète)
- `timeout=(5, 60)` : max **5 secondes pour se connecter**, **60 secondes pour recevoir la réponse**. **Sans timeout, ton site peut rester bloqué indéfiniment.**

### Les exceptions : `try / except`
Une **exception** est une erreur qui arrête le programme, sauf si on l'attrape.

```python
try:
    # on essaie
except requests.RequestException:
    # si ça rate, on fait ça à la place
```

### Notre propre erreur : `N8nError`
On crée un type d'erreur à nous, pour distinguer « problème avec n8n » du reste, et le gérer au même endroit.

### Valider la réponse
**Ne fais jamais confiance à ce que tu reçois**, même de ton propre n8n. On vérifie que `reply` est du texte et que `escalate` est un booléen. C'est une habitude de sécurité.

### Les réglages
L'adresse et la clé viennent de `settings.py` (qui lit `.env`). On ne les écrit **jamais** dans le code.

## Étapes

1. **Branche** : `git switch -c feature/ch09-n8n`
2. **Installer `requests`** si besoin (`python -m pip install requests`) et régénérer `requirements.txt`.
3. **Créer** `assistant/services/n8n.py` avec la fonction `ask_agent`.
4. **Tester dans le shell Django**, sans écrire encore de page.
5. **Provoquer des pannes** exprès pour voir que le site réagit bien.

## Comment savoir que ça marche

Dans `python manage.py shell` :

```python
from assistant.services.n8n import ask_agent
ask_agent(session_id="test", message="Comment changer mon mot de passe ?", user=None, faq_context=[])
```
→ renvoie un dictionnaire `{"reply": "...", "escalate": ...}`.

Tests de panne :
- mets une **mauvaise clé** dans `.env` → `N8nError` (403)
- mets une **mauvaise URL** → `N8nError`, pas un plantage
- désactive le workflow n8n → `N8nError`

## À toi de jouer

Ajoute une limite de longueur : si `message` dépasse 2000 caractères, lève `N8nError` **avant** d'appeler n8n. Pourquoi ? Pour ne pas payer des appels IA abusifs.

## Le code

### Créer le dossier

`assistant/services/` doit contenir un fichier vide `__init__.py` (c'est lui qui dit à Python « ce dossier est un paquet importable ») et `n8n.py`.

### `assistant/services/n8n.py`

```python
import requests
from django.conf import settings


class N8nError(Exception):
    """Problème de communication avec l'agent n8n."""


def ask_agent(*, session_id, message, user, faq_context):
    if not settings.N8N_WEBHOOK_URL or not settings.N8N_API_KEY:
        raise N8nError("n8n n'est pas configuré.")

    payload = {
        "session_id": str(session_id),
        "message": message,
        "user": {
            "id": user.id if user else None,
            "role": getattr(user, "role", "anonymous"),
        },
        "faq_context": faq_context,
    }

    try:
        response = requests.post(
            settings.N8N_WEBHOOK_URL,
            json=payload,
            headers={"X-API-Key": settings.N8N_API_KEY},
            timeout=(5, 60),
        )
        response.raise_for_status()
        data = response.json()
    except (requests.RequestException, ValueError) as exc:
        raise N8nError("L'assistant est indisponible.") from exc

    reply = data.get("reply") if isinstance(data, dict) else None
    escalate = data.get("escalate") if isinstance(data, dict) else None
    if not isinstance(reply, str) or not isinstance(escalate, bool):
        raise N8nError("Réponse inattendue de l'assistant.")

    return {"reply": reply, "escalate": escalate}
```

*Explication, par blocs :*
- `class N8nError(Exception)` : une nouvelle sorte d'erreur, qui **hérite** de `Exception`. Elle ne contient rien de plus : son nom suffit à la reconnaître.
- `def ask_agent(*, session_id, ...)` : le `*,` oblige à écrire **les noms** des paramètres à l'appel (`ask_agent(message="...")`), ce qui évite de mélanger l'ordre.
- Le premier `if` : si l'adresse ou la clé manquent, on le dit clairement.
- `payload` : le dictionnaire qui deviendra le JSON du contrat. `getattr(user, "role", "anonymous")` lit `user.role`, ou `"anonymous"` s'il n'y a pas d'utilisateur.
- `raise_for_status()` : transforme une réponse d'erreur (403, 500…) en exception.
- `except (requests.RequestException, ValueError)` : on attrape **toutes les pannes réseau** (`RequestException`) et le cas « la réponse n'est pas du JSON » (`ValueError`). On relance une `N8nError` au message **propre, sans détail technique** pour l'utilisateur. `from exc` conserve la cause pour les logs.
- Le dernier bloc **valide** la forme de la réponse avant de la laisser entrer dans ton application.

### Tester sans n8n : l'idée du « faux »

On ne veut pas appeler le vrai n8n dans les tests (lent, payant, parfois en panne). On le **remplace** par un faux le temps du test. Ce sera au chapitre 12 ; retiens pour l'instant que c'est la raison pour laquelle on a isolé tout l'appel dans **une seule fonction**.

## Commit

```powershell
git add .
git commit -m "feat: service d'appel à l'agent n8n avec gestion d'erreurs et validation"
git push -u origin feature/ch09-n8n
```
