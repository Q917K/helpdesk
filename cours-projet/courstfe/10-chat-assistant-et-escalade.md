# Chapitre 10 : Chat assistant et escalade en ticket

## Objectif

Une page de chat où l'utilisateur discute avec l'agent n8n. L'historique est conservé en base, et si l'IA ne sait pas répondre, un bouton **« Créer un ticket »** reprend la conversation.

## Concepts

- **Endpoint JSON** : une vue qui reçoit du JSON et renvoie du JSON (appelée par `fetch` en JavaScript).
- **CSRF** : une requête POST en JavaScript doit envoyer le jeton CSRF dans un en-tête.
- **Dégradation douce** : si n8n est en panne, l'utilisateur voit un message clair et peut créer un ticket quand même.
- **Limitation de débit** : chaque message coûte (modèle de langage), donc on limite.

## Étapes

```powershell
git switch -c feature/ch10-chat
```

### 1. L'endpoint (`assistant/views.py`)

```python
import json
from datetime import timedelta
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import render
from django.utils import timezone
from django.views.decorators.http import require_POST
from .models import ChatSession, ChatMessage
from .services.n8n import ask_agent, N8nError
from faq.services import search_faq

MAX_PER_MINUTE = 10

@login_required
def chat_page(request):
    session = ChatSession.objects.create(user=request.user)
    return render(request, "assistant/chat.html", {"session_id": session.id})

@login_required
@require_POST
def ask(request):
    try:
        body = json.loads(request.body or "{}")
    except json.JSONDecodeError:
        return JsonResponse({"error": "JSON invalide"}, status=400)

    message = (body.get("message") or "").strip()[:1000]
    if not message:
        return JsonResponse({"error": "Message vide"}, status=400)

    # la session doit appartenir à l'utilisateur connecté
    try:
        session = ChatSession.objects.get(pk=body.get("session_id"), user=request.user)
    except (ChatSession.DoesNotExist, ValueError):
        return JsonResponse({"error": "Session inconnue"}, status=404)

    recent = ChatMessage.objects.filter(
        session__user=request.user, sender="user",
        created_at__gte=timezone.now() - timedelta(minutes=1)).count()
    if recent >= MAX_PER_MINUTE:
        return JsonResponse({"error": "Trop de messages, patiente un instant."}, status=429)

    ChatMessage.objects.create(session=session, sender="user", content=message)
    faq = [{"question": e.question, "answer": e.answer} for e in search_faq(message, 3)]

    try:
        result = ask_agent(session_id=session.id, message=message, user=request.user, faq_context=faq)
    except N8nError:
        result = {"reply": "L'assistant est indisponible. Tu peux créer un ticket pour qu'un agent te réponde.",
                  "escalate": True}

    ChatMessage.objects.create(session=session, sender="ai", content=result["reply"])
    return JsonResponse(result)
```

Points importants :

- `get(pk=..., user=request.user)` : impossible d'écrire dans la conversation d'un autre
- le message est tronqué à 1000 caractères
- en cas d'échec, `escalate: True` pousse vers le ticket

### 2. URL (`assistant/urls.py`)

```python
from django.urls import path
from . import views

urlpatterns = [
    path("", views.chat_page, name="chat"),
    path("ask/", views.ask, name="chat_ask"),
]
```

Dans `config/urls.py` : `path("assistant/", include("assistant.urls"))`. Ajoute un lien « Assistant » dans `base.html`.

### 3. La page (`templates/assistant/chat.html`)

```html
{% extends "base.html" %}
{% block content %}
<h1>Assistant</h1>
<div id="log" class="border rounded p-3 mb-3" style="height:350px; overflow:auto"></div>
<form id="form" class="d-flex gap-2">
  <input id="msg" class="form-control" maxlength="1000" autocomplete="off" placeholder="Pose ta question…">
  <button class="btn btn-primary">Envoyer</button>
</form>
<div id="escalate" class="mt-3" hidden>
  <a id="ticketLink" class="btn btn-outline-danger">Créer un ticket avec cette conversation</a>
</div>

<script>
const SESSION_ID = "{{ session_id }}";
const CSRF = "{{ csrf_token }}";
const log = document.getElementById("log");
let transcript = [];

function add(who, text) {
  const p = document.createElement("p");
  p.className = who === "user" ? "text-end" : "";
  p.textContent = text;                 // textContent : jamais innerHTML (anti-XSS)
  log.appendChild(p); log.scrollTop = log.scrollHeight;
  transcript.push((who === "user" ? "Moi : " : "Assistant : ") + text);
}

document.getElementById("form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const input = document.getElementById("msg");
  const message = input.value.trim(); if (!message) return;
  input.value = ""; add("user", message);

  const r = await fetch("{% url 'chat_ask' %}", {
    method: "POST",
    headers: {"Content-Type": "application/json", "X-CSRFToken": CSRF},
    body: JSON.stringify({session_id: SESSION_ID, message})
  });
  const data = await r.json();
  add("ai", data.reply || data.error || "Erreur");
  if (data.escalate) {
    const q = new URLSearchParams({title: message.slice(0, 80), description: transcript.join("\n")});
    const link = document.getElementById("ticketLink");
    link.href = "{% url 'ticket_create' %}?" + q;
    document.getElementById("escalate").hidden = false;
  }
});
</script>
{% endblock %}
```

Remarque : `p.textContent = text` (pas `innerHTML`) : si l'IA ou l'utilisateur écrit du HTML/JavaScript, il s'affiche comme du texte et ne s'exécute pas.

### 4. Pré-remplir le ticket (`tickets/views.py`)

Dans `TicketCreateView` :

```python
def get_initial(self):
    return {
        "title": self.request.GET.get("title", "")[:200],
        "description": self.request.GET.get("description", "")[:5000],
    }
```

L'utilisateur relit et valide : **c'est lui qui crée le ticket**, pas l'IA.

### 5. Voir les conversations dans l'admin (`assistant/admin.py`)

Enregistre `ChatSession` avec un `TabularInline` de `ChatMessage` (même principe que les leçons au chapitre 3 du cours IBM) : utile pour auditer ce que dit l'IA.

## Points de contrôle

- [ ] Tu envoies un message, la réponse de l'agent s'affiche
- [ ] Question hors FAQ → le bouton « Créer un ticket » apparaît et pré-remplit le formulaire
- [ ] Coupe le workflow n8n (désactive-le) : le chat affiche le message de secours, pas une erreur 500
- [ ] Les messages sont visibles dans l'admin

## À toi de jouer

1. Affiche un indicateur « … » pendant l'attente de la réponse, et désactive le bouton Envoyer.
2. Ajoute des boutons 👍 / 👎 sur chaque réponse de l'IA : nouveau champ `rating` sur `ChatMessage` + endpoint. Utile pour améliorer la FAQ.
3. Dans l'admin, crée une action « Transformer cette conversation en ticket ».

## Commit

```
feat: chat assistant relié à n8n avec escalade vers un ticket
```
