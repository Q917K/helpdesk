# Chapitre 06 : Tickets

## Objectif

Créer, lister et consulter des tickets, avec des règles claires : un client ne voit que **ses** tickets, un agent voit tout et peut changer le statut et répondre.

## Concepts

- **Filtrer dans `get_queryset`** : la règle de visibilité vit à un seul endroit.
- **Vues génériques** (chapitre 4 du cours IBM) : `ListView`, `CreateView`, `DetailView`.
- **Ne jamais faire confiance au formulaire** : l'auteur d'un ticket est défini côté serveur, pas par un champ caché.

## Étapes

```powershell
git switch -c feature/ch06-tickets
```

### 1. Formulaires (`tickets/forms.py`)

```python
from django import forms
from .models import Ticket, TicketMessage

class TicketForm(forms.ModelForm):
    class Meta:
        model = Ticket
        fields = ("title", "description", "category", "priority")

class MessageForm(forms.ModelForm):
    class Meta:
        model = TicketMessage
        fields = ("content",)

class StatusForm(forms.ModelForm):          # réservé aux agents
    class Meta:
        model = Ticket
        fields = ("status", "assigned_to")
```

### 2. Règle de visibilité (`tickets/views.py`)

```python
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import ListView, CreateView, DetailView

class VisibleTicketsMixin(LoginRequiredMixin):
    def get_queryset(self):
        qs = Ticket.objects.select_related("author", "category", "assigned_to")
        if self.request.user.is_staff_member:
            return qs
        return qs.filter(author=self.request.user)

class TicketListView(VisibleTicketsMixin, ListView):
    template_name = "tickets/ticket_list.html"
    context_object_name = "tickets"
    paginate_by = 20

    def get_queryset(self):
        qs = super().get_queryset()
        status = self.request.GET.get("status")
        return qs.filter(status=status) if status else qs

class TicketCreateView(LoginRequiredMixin, CreateView):
    form_class = TicketForm
    template_name = "tickets/ticket_form.html"

    def form_valid(self, form):
        form.instance.author = self.request.user       # jamais depuis le formulaire
        return super().form_valid(form)
```

Pour `success_url`, redirige vers le détail : `return reverse("ticket_detail", args=[self.object.pk])`.

### 3. Détail + réponse + changement de statut

```python
class TicketDetailView(VisibleTicketsMixin, DetailView):
    template_name = "tickets/ticket_detail.html"
    context_object_name = "ticket"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        msgs = self.object.messages.select_related("author")
        if not self.request.user.is_staff_member:
            msgs = msgs.filter(is_internal=False)          # cache les notes internes
        ctx["ticket_messages"] = msgs
        ctx["message_form"] = MessageForm()
        if self.request.user.is_staff_member:
            ctx["status_form"] = StatusForm(instance=self.object)
        return ctx
```

Les actions (POST) dans des vues-fonctions séparées :

```python
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect

@login_required
def add_message(request, pk):
    ticket = get_object_or_404(Ticket, pk=pk)
    if not (request.user.is_staff_member or ticket.author == request.user):
        raise PermissionDenied
    form = MessageForm(request.POST)
    if request.method == "POST" and form.is_valid():
        msg = form.save(commit=False)
        msg.ticket, msg.author = ticket, request.user
        msg.is_internal = request.user.is_staff_member and "internal" in request.POST
        msg.save()
    return redirect("ticket_detail", pk=pk)

@login_required
def update_status(request, pk):
    if not request.user.is_staff_member:
        raise PermissionDenied
    ticket = get_object_or_404(Ticket, pk=pk)
    form = StatusForm(request.POST, instance=ticket)
    if request.method == "POST" and form.is_valid():
        form.save()
    return redirect("ticket_detail", pk=pk)
```

### 4. URL (`tickets/urls.py`)

```python
from django.urls import path
from . import views

urlpatterns = [
    path("", views.TicketListView.as_view(), name="ticket_list"),
    path("tickets/new/", views.TicketCreateView.as_view(), name="ticket_create"),
    path("tickets/<int:pk>/", views.TicketDetailView.as_view(), name="ticket_detail"),
    path("tickets/<int:pk>/message/", views.add_message, name="ticket_message"),
    path("tickets/<int:pk>/status/", views.update_status, name="ticket_status"),
]
```

### 5. Templates

Crée `templates/tickets/ticket_list.html`, `ticket_form.html`, `ticket_detail.html` qui étendent `base.html`. Dans la liste : un tableau (`titre`, `statut`, `priorité`, `auteur`, date). Dans le détail : la description, la liste `ticket_messages`, le formulaire de réponse, et — pour les agents — le formulaire de statut.

> Rappelle-toi : chaque `<form method="post">` contient `{% csrf_token %}`.

## Points de contrôle

- [ ] Client A crée un ticket ; client B **ne le voit pas** dans sa liste
- [ ] Client B ouvre l'URL du ticket de A à la main : **404** (grâce au `get_queryset` filtré)
- [ ] L'agent voit tout, change le statut, ajoute une note interne que le client ne voit pas

## À toi de jouer

1. Ajoute un filtre par statut dans la liste (liens « Ouverts / En cours / Résolus »).
2. Affiche un badge de couleur selon la priorité (`{% if ticket.priority == "high" %}`).
3. Ajoute `assigned_to` avec uniquement des **agents** dans la liste déroulante (`limit_choices_to` ou filtre dans `StatusForm.__init__`).

## Commit

```
feat: création, liste, détail et suivi des tickets
```
