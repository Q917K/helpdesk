# Chapitre 06 : Les tickets

## Ce qu'on va faire (en mots simples)

C'est le cœur du helpdesk. On construit 3 pages :

1. **Liste des tickets** : un client voit les siens, un agent voit tous les tickets
2. **Création d'un ticket** : un formulaire (titre, description, catégorie, priorité)
3. **Détail d'un ticket** : la discussion (les messages), et pour un agent, le changement de statut

Le point délicat n'est pas d'afficher : c'est de **protéger**. Un client ne doit **jamais** voir le ticket d'un autre, même s'il devine l'adresse (`/tickets/5/`). Donc la restriction se fait **côté serveur**, dans la requête vers la base, pas seulement en cachant des boutons.

## Les notions

### Les vues génériques (classes)
Django fournit des vues prêtes à l'emploi pour les cas courants :

| Vue | Rôle |
|---|---|
| `ListView` | Affiche une **liste** d'objets |
| `DetailView` | Affiche **un** objet |
| `CreateView` | Affiche un formulaire et **crée** un objet |

Tu les « règles » avec quelques attributs (`model = Ticket`, `template_name = ...`). Tu n'écris que ce qui est spécifique à ton cas.

### Restreindre ce que chacun voit : `get_queryset`
Une vue générique appelle une méthode `get_queryset` pour savoir **quelles lignes de la base elle a le droit d'utiliser**. Si tu la remplaces, tu contrôles tout :

- agent → `Ticket.objects.all()` (tous)
- client → `Ticket.objects.filter(author=request.user)` (seulement les siens)

Résultat : si un client tape l'adresse d'un ticket qui n'est pas à lui, Django répond **404 (introuvable)**, comme si le ticket n'existait pas.

### Le ModelForm
Un **formulaire généré à partir d'un modèle** : tu dis quels champs, Django fait le reste (champs, vérifications, enregistrement).

### `form_valid` : ce qui se passe quand le formulaire est correct
Avant d'enregistrer, on peut ajouter des infos que l'utilisateur ne saisit pas : ici, **l'auteur** du ticket = la personne connectée.

### Le mixin
Une petite classe qu'on **ajoute** à une vue pour lui donner un pouvoir. `LoginRequiredMixin` = « il faut être connecté ». On le met **en premier** dans la liste.

## Étapes

1. **Branche** : `git switch -c feature/ch06-tickets`
2. **Formulaires** : un pour créer un ticket, un pour écrire un message.
3. **Vues** : liste, création, détail (+ ajout de message), changement de statut réservé aux agents.
4. **URLs** de l'app `tickets`, et branchement dans `config/urls.py`.
5. **Templates** : liste, détail, formulaire de création.
6. **Tester les droits** avec **deux comptes** : un client et un agent (change le rôle d'un compte dans l'admin).

## Comment savoir que ça marche

- Le client A crée un ticket ; il le voit dans sa liste
- Le client B ne le voit **pas** dans sa liste, et `/tickets/<id>/` renvoie **404** pour lui
- L'agent voit **tous** les tickets et peut changer le statut
- Un message ajouté apparaît dans la discussion, avec son auteur et sa date

## À toi de jouer

Ajoute un filtre dans la liste : `?status=open` n'affiche que les tickets ouverts. Indice : dans `get_queryset`, lis `self.request.GET.get("status")` et ajoute `.filter(status=...)`.

## Le code

### `tickets/forms.py`

```python
from django import forms
from .models import Ticket, TicketMessage


class TicketForm(forms.ModelForm):
    class Meta:
        model = Ticket
        fields = ["title", "description", "category", "priority"]


class MessageForm(forms.ModelForm):
    class Meta:
        model = TicketMessage
        fields = ["body"]
        labels = {"body": "Votre message"}
```

*Explication :* on liste **seulement** les champs que l'utilisateur doit remplir. `author`, `status`, `assigned_to` ne sont **pas** dedans : ils ne doivent pas pouvoir être modifiés par un client malin.

### `tickets/views.py`

```python
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views.decorators.http import require_POST
from django.views.generic import CreateView, DetailView, ListView

from .forms import MessageForm, TicketForm
from .models import Ticket


class TicketQuerysetMixin:
    """Un agent voit tout ; un client voit seulement ses tickets."""

    def get_queryset(self):
        qs = Ticket.objects.select_related("author", "category")
        if self.request.user.is_agent:
            return qs
        return qs.filter(author=self.request.user)


class TicketListView(LoginRequiredMixin, TicketQuerysetMixin, ListView):
    template_name = "tickets/ticket_list.html"
    context_object_name = "tickets"
    paginate_by = 20


class TicketDetailView(LoginRequiredMixin, TicketQuerysetMixin, DetailView):
    template_name = "tickets/ticket_detail.html"
    context_object_name = "ticket"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["message_form"] = MessageForm()
        return context


class TicketCreateView(LoginRequiredMixin, CreateView):
    form_class = TicketForm
    template_name = "tickets/ticket_form.html"
    success_url = reverse_lazy("ticket_list")

    def get_initial(self):
        initial = super().get_initial()
        initial["title"] = self.request.GET.get("title", "")
        initial["description"] = self.request.GET.get("description", "")
        return initial

    def form_valid(self, form):
        form.instance.author = self.request.user
        return super().form_valid(form)


@login_required
@require_POST
def add_message(request, pk):
    qs = Ticket.objects.all() if request.user.is_agent else Ticket.objects.filter(author=request.user)
    ticket = get_object_or_404(qs, pk=pk)
    form = MessageForm(request.POST)
    if form.is_valid():
        message = form.save(commit=False)
        message.ticket = ticket
        message.author = request.user
        message.save()
    return redirect("ticket_detail", pk=ticket.pk)


@login_required
@require_POST
def change_status(request, pk):
    if not request.user.is_agent:
        return HttpResponseForbidden("Réservé aux agents.")
    ticket = get_object_or_404(Ticket, pk=pk)
    new_status = request.POST.get("status")
    if new_status in Ticket.Status.values:
        ticket.status = new_status
        ticket.save(update_fields=["status", "updated_at"])
    return redirect("ticket_detail", pk=ticket.pk)
```

*Explication, par morceaux :*
- **`TicketQuerysetMixin`** : le cœur de la sécurité. Un seul endroit décide « qui voit quoi ». Il est réutilisé par la liste **et** le détail, donc impossible d'oublier la règle quelque part.
- `select_related("author", "category")` : charge l'auteur et la catégorie **en même temps** que le ticket (une seule requête SQL au lieu d'une par ligne). C'est une optimisation, pas une obligation.
- `paginate_by = 20` : affiche 20 tickets par page.
- `get_context_data` : ajoute des **variables au template** (ici le formulaire de message).
- `get_initial` : pré-remplit le formulaire de création à partir de l'adresse (`?title=...`). On s'en servira au chapitre 10.
- `form.instance.author = self.request.user` : **c'est le serveur qui fixe l'auteur**, jamais l'utilisateur.
- `commit=False` : « prépare l'objet mais n'enregistre pas encore » pour pouvoir compléter `ticket` et `author` avant `save()`.
- `@require_POST` : cette fonction refuse tout sauf les envois de formulaire.
- `Ticket.Status.values` : liste des valeurs valides ; on vérifie que le statut reçu en fait partie.

### `tickets/urls.py`

```python
from django.urls import path
from . import views

urlpatterns = [
    path("", views.TicketListView.as_view(), name="ticket_list"),
    path("new/", views.TicketCreateView.as_view(), name="ticket_create"),
    path("<int:pk>/", views.TicketDetailView.as_view(), name="ticket_detail"),
    path("<int:pk>/message/", views.add_message, name="ticket_add_message"),
    path("<int:pk>/status/", views.change_status, name="ticket_change_status"),
]
```

*Explication :* `<int:pk>` capture un nombre dans l'adresse (`/tickets/12/` → `pk = 12`). `.as_view()` transforme la classe en fonction utilisable par `path`.

Dans `config/urls.py`, ajoute :

```python
path("tickets/", include("tickets.urls")),
```

Et pour que la page d'accueil mène aux tickets :

```python
from django.views.generic import RedirectView
path("", RedirectView.as_view(pattern_name="ticket_list")),
```

### `templates/tickets/ticket_list.html`

```html
{% extends "base.html" %}
{% block content %}
<div class="d-flex justify-content-between mb-3">
  <h1 class="h4">{% if user.is_agent %}Tous les tickets{% else %}Mes tickets{% endif %}</h1>
  <a class="btn btn-primary" href="{% url 'ticket_create' %}">Nouveau ticket</a>
</div>
<table class="table bg-white">
  <thead><tr><th>#</th><th>Titre</th><th>Statut</th><th>Priorité</th><th>Créé</th></tr></thead>
  <tbody>
  {% for t in tickets %}
    <tr>
      <td>{{ t.pk }}</td>
      <td><a href="{% url 'ticket_detail' t.pk %}">{{ t.title }}</a></td>
      <td>{{ t.get_status_display }}</td>
      <td>{{ t.get_priority_display }}</td>
      <td>{{ t.created_at|date:"d/m/Y H:i" }}</td>
    </tr>
  {% empty %}
    <tr><td colspan="5" class="text-muted">Aucun ticket.</td></tr>
  {% endfor %}
  </tbody>
</table>
{% endblock %}
```

*Explication :* `get_status_display` affiche le **texte lisible** (« Ouvert ») plutôt que la valeur (`open`). `{% empty %}` s'affiche s'il n'y a aucun ticket.

### `templates/tickets/ticket_form.html`

```html
{% extends "base.html" %}
{% block content %}
<div class="col-md-8 mx-auto card card-body">
  <h1 class="h4 mb-3">Nouveau ticket</h1>
  <form method="post">
    {% csrf_token %}
    {{ form.as_p }}
    <button class="btn btn-primary">Envoyer</button>
  </form>
</div>
{% endblock %}
```

### `templates/tickets/ticket_detail.html`

```html
{% extends "base.html" %}
{% block content %}
<h1 class="h4">#{{ ticket.pk }} {{ ticket.title }}</h1>
<p class="text-muted">
  Par {{ ticket.author.username }} · {{ ticket.get_status_display }} · {{ ticket.get_priority_display }}
</p>
<div class="card card-body mb-3">{{ ticket.description|linebreaks }}</div>

{% if user.is_agent %}
<form method="post" action="{% url 'ticket_change_status' ticket.pk %}" class="mb-3 d-flex gap-2">
  {% csrf_token %}
  <select name="status" class="form-select w-auto">
    <option value="open">Ouvert</option>
    <option value="in_progress">En cours</option>
    <option value="closed">Fermé</option>
  </select>
  <button class="btn btn-outline-primary">Changer le statut</button>
</form>
{% endif %}

<h2 class="h5">Discussion</h2>
{% for m in ticket.messages.all %}
  <div class="card card-body mb-2">
    <strong>{{ m.author.username }}</strong>
    <small class="text-muted">{{ m.created_at|date:"d/m/Y H:i" }}</small>
    {{ m.body|linebreaks }}
  </div>
{% endfor %}

<form method="post" action="{% url 'ticket_add_message' ticket.pk %}">
  {% csrf_token %}
  {{ message_form.as_p }}
  <button class="btn btn-primary">Répondre</button>
</form>
{% endblock %}
```

*Explication :* `ticket.messages.all` utilise le `related_name="messages"` défini au chapitre 04. `linebreaks` conserve les retours à la ligne. Django **échappe** le HTML automatiquement : un message contenant `<script>` s'affiche en texte, il ne s'exécute pas.

## Commit

```powershell
git add .
git commit -m "feat: tickets (liste, création, détail, messages, statut) avec droits par rôle"
git push -u origin feature/ch06-tickets
```
