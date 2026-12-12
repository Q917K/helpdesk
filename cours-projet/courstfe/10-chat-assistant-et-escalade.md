# Chapitre 10 : Le chat et la création de ticket (escalade)

## Ce qu'on va faire (en mots simples)

On assemble tout : une **page de chat** où l'utilisateur tape une question, et la réponse de l'agent apparaît **sans recharger la page**. Si l'agent dit « je ne sais pas » (`escalate: true`), on affiche un bouton **« Créer un ticket »** qui ouvre le formulaire de ticket **déjà pré-rempli** avec la question.

Ce qui se passe quand l'utilisateur envoie un message :

```
Navigateur ──(JSON)──▶ Django /assistant/ask/
                          1. vérifie que tu es connecté, limite le débit
                          2. cherche dans la FAQ (search_faq)
                          3. appelle n8n (ask_agent)
                          4. enregistre les messages en base
Navigateur ◀──(JSON)──── { reply, escalate, ticket_url }
```

## Les notions

### Le JavaScript du navigateur : `fetch`
Pour envoyer un message **sans recharger la page**, un petit JavaScript appelle ton serveur avec `fetch(...)`, reçoit du JSON, puis **modifie la page**. C'est ce qui donne l'effet « chat ».

### Une vue qui renvoie du JSON
Au lieu d'une page HTML, la vue renvoie `JsonResponse({...})`. C'est ce que le JavaScript sait lire.

### Le jeton CSRF avec `fetch`
Un formulaire normal contient `{% csrf_token %}`. Avec `fetch`, tu envoies le jeton **dans un en-tête** : `X-CSRFToken`. Sans lui, Django refuse la requête (403).

### La limite de débit (*rate limit*)
Chaque appel à n8n **coûte de l'argent** (IA). Sans limite, un utilisateur malveillant peut en envoyer des milliers. On limite ici à **10 messages par minute et par utilisateur**, avec le cache de Django.

### Affichage sûr : `textContent`
Pour afficher un message, utilise `textContent` et **jamais `innerHTML`**. Avec `innerHTML`, un texte contenant `<script>` pourrait s'exécuter (faille **XSS**).

### Pré-remplir un formulaire
On passe la question dans l'adresse : `/tickets/new/?title=...&description=...`. Tu as déjà préparé `get_initial` au chapitre 06.

## Étapes

1. **Branche** : `git switch -c feature/ch10-chat`
2. **Écrire la vue `ask`** (JSON) et la vue `chat` (page).
3. **URLs** de l'app `assistant`, branchement dans `config/urls.py`.
4. **Template `chat.html`** avec le JavaScript.
5. **Tester** avec une question couverte par la FAQ, puis une question absente.
6. **Tester les pannes** : mauvaise URL n8n → message poli + bouton « Créer un ticket ».

## Comment savoir que ça marche

- Une question de la FAQ obtient une réponse, sans rechargement
- Une question hors FAQ → réponse « je ne sais pas » **et** bouton « Créer un ticket »
- Le bouton ouvre le formulaire avec le **titre et la description déjà remplis**
- 11 messages en moins d'une minute → le 11e est refusé (429)
- n8n coupé → message d'excuse, **pas d'erreur 500**

## À toi de jouer

Au rechargement de la page, l'historique de la conversation disparaît. Les messages sont déjà en base (`ChatMessage`) : charge-les dans la vue `chat` et affiche-les au démarrage.

## Le code

### `assistant/views.py`

```python
import json

from django.contrib.auth.decorators import login_required
from django.core.cache import cache
from django.http import JsonResponse
from django.shortcuts import render
from django.urls import reverse
from django.views.decorators.http import require_POST
from urllib.parse import urlencode

from faq.services import search_faq
from .models import ChatMessage, ChatSession
from .services.n8n import N8nError, ask_agent

RATE_LIMIT = 10          # messages
RATE_WINDOW = 60         # par minute


@login_required
def chat(request):
    session, _ = ChatSession.objects.get_or_create(user=request.user)
    return render(request, "assistant/chat.html", {"session_id": session.id})


@login_required
@require_POST
def ask(request):
    key = f"chat-rate-{request.user.pk}"
    count = cache.get(key, 0)
    if count >= RATE_LIMIT:
        return JsonResponse({"error": "Trop de messages, patientez une minute."}, status=429)
    cache.set(key, count + 1, RATE_WINDOW)

    try:
        data = json.loads(request.body)
        message = str(data.get("message", "")).strip()
    except (ValueError, AttributeError):
        return JsonResponse({"error": "Requête invalide."}, status=400)

    if not message or len(message) > 2000:
        return JsonResponse({"error": "Message vide ou trop long."}, status=400)

    session, _ = ChatSession.objects.get_or_create(user=request.user)
    ChatMessage.objects.create(session=session, sender="user", content=message)

    faq_context = [
        {"question": e.question, "answer": e.answer} for e in search_faq(message, limit=5)
    ]

    try:
        result = ask_agent(
            session_id=session.id, message=message,
            user=request.user, faq_context=faq_context,
        )
    except N8nError:
        result = {
            "reply": "Je ne peux pas répondre pour le moment. Vous pouvez créer un ticket.",
            "escalate": True,
        }

    ChatMessage.objects.create(session=session, sender="bot", content=result["reply"])

    ticket_url = None
    if result["escalate"]:
        query = urlencode({"title": message[:100], "description": message})
        ticket_url = reverse("ticket_create") + "?" + query

    return JsonResponse({"reply": result["reply"], "escalate": result["escalate"], "ticket_url": ticket_url})
```

*Explication :*
- `get_or_create` : « récupère la session de cet utilisateur, ou crée-la si elle n'existe pas ». Le `_` ignore le 2e élément qu'il renvoie (créée ou non).
- **Limite de débit** : le cache compte les messages sur 60 secondes ; au-delà de 10, on répond **429**.
- `json.loads(request.body)` lit le JSON envoyé par le navigateur ; si c'est invalide → **400**.
- On **valide** le message (non vide, 2000 caractères max) avant tout appel payant.
- `search_faq` + `ask_agent` : les deux briques des chapitres 07 et 09.
- `except N8nError` : en cas de panne, on **fabrique** une réponse de secours avec `escalate: True` : le visiteur n'est jamais bloqué.
- `urlencode(...)` : encode proprement les caractères spéciaux pour les mettre dans une adresse.

*À savoir :* le cache par défaut de Django est **en mémoire**, par processus. Suffisant en développement ; en production avec plusieurs processus, utilise un cache partagé (Redis, par exemple).

### `assistant/urls.py`

```python
from django.urls import path
from . import views

urlpatterns = [
    path("", views.chat, name="chat"),
    path("ask/", views.ask, name="chat_ask"),
]
```

Dans `config/urls.py` : `path("assistant/", include("assistant.urls")),`

### `templates/assistant/chat.html`

```html
{% extends "base.html" %}
{% block content %}
<h1 class="h4 mb-3">Assistant</h1>
<div id="messages" class="card card-body mb-3" style="min-height:300px; max-height:60vh; overflow:auto"></div>
<form id="chat-form" class="d-flex gap-2">
  <input id="chat-input" class="form-control" autocomplete="off" placeholder="Votre question..." required maxlength="2000">
  <button class="btn btn-primary">Envoyer</button>
</form>

<script>
  const messages = document.getElementById("messages");
  const form = document.getElementById("chat-form");
  const input = document.getElementById("chat-input");

  function getCookie(name) {
    const m = document.cookie.match("(^|;)\\s*" + name + "=([^;]+)");
    return m ? decodeURIComponent(m[2]) : "";
  }

  function addBubble(text, who) {
    const div = document.createElement("div");
    div.className = "mb-2 " + (who === "user" ? "text-end" : "");
    const span = document.createElement("span");
    span.className = "d-inline-block p-2 rounded " + (who === "user" ? "bg-primary text-white" : "bg-light border");
    span.textContent = text;           // textContent : jamais innerHTML
    div.appendChild(span);
    messages.appendChild(div);
    messages.scrollTop = messages.scrollHeight;
    return div;
  }

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    const text = input.value.trim();
    if (!text) return;
    addBubble(text, "user");
    input.value = "";
    const waiting = addBubble("...", "bot");

    try {
      const r = await fetch("{% url 'chat_ask' %}", {
        method: "POST",
        headers: { "Content-Type": "application/json", "X-CSRFToken": getCookie("csrftoken") },
        body: JSON.stringify({ message: text }),
      });
      const data = await r.json();
      waiting.remove();
      if (!r.ok) { addBubble(data.error || "Erreur.", "bot"); return; }
      addBubble(data.reply, "bot");
      if (data.escalate && data.ticket_url) {
        const a = document.createElement("a");
        a.href = data.ticket_url;
        a.className = "btn btn-sm btn-outline-primary mb-2";
        a.textContent = "Créer un ticket";
        messages.appendChild(a);
      }
    } catch (err) {
      waiting.remove();
      addBubble("Erreur de connexion.", "bot");
    }
  });
</script>
{% endblock %}
```

*Explication :*
- `getCookie("csrftoken")` : lit le jeton CSRF que Django a déposé dans un cookie, pour l'envoyer dans l'en-tête.
- `e.preventDefault()` : empêche le rechargement normal de la page.
- `async / await` : permet d'**attendre** la réponse du serveur sans bloquer la page.
- `waiting` : une bulle « ... » affichée pendant l'attente, retirée à l'arrivée de la réponse.
- Si `data.escalate` est vrai, on ajoute un lien « Créer un ticket » vers l'adresse pré-remplie.
- `JSON.stringify` : transforme l'objet JavaScript en texte JSON.

## Commit

```powershell
git add .
git commit -m "feat: chat assistant avec escalade vers un ticket pré-rempli"
git push -u origin feature/ch10-chat
```
