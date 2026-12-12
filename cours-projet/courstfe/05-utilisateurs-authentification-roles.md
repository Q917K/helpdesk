# Chapitre 05 : Utilisateurs, authentification, rôles

## Objectif

Inscription, connexion, déconnexion, et contrôle d'accès selon le rôle (client / agent / admin).

## Concepts

- **Authentification** : prouver qui on est. **Autorisation** : ce qu'on a le droit de faire.
- Django fournit déjà vues de login/logout, hachage des mots de passe, sessions. On n'écrit **que** l'inscription et les règles de rôle.
- On protège **côté serveur** (vues). Cacher un bouton dans le template ne protège rien.

## Étapes

```powershell
git switch -c feature/ch05-auth
```

### 1. Layout de base avec Bootstrap

Crée `templates/base.html` à la racine du projet (dossier `templates/` à côté de `manage.py`) :

```html
<!doctype html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <title>{% block title %}Helpdesk{% endblock %}</title>
  <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
</head>
<body>
<nav class="navbar navbar-expand bg-light border-bottom px-3">
  <a class="navbar-brand" href="/">Helpdesk</a>
  <div class="ms-auto">
    {% if user.is_authenticated %}
      <span class="me-2">{{ user.username }} ({{ user.get_role_display }})</span>
      <form method="post" action="{% url 'logout' %}" class="d-inline">
        {% csrf_token %}<button class="btn btn-sm btn-outline-secondary">Déconnexion</button>
      </form>
    {% else %}
      <a class="btn btn-sm btn-primary" href="{% url 'login' %}">Connexion</a>
      <a class="btn btn-sm btn-link" href="{% url 'signup' %}">Inscription</a>
    {% endif %}
  </div>
</nav>
<main class="container py-4">{% block content %}{% endblock %}</main>
</body>
</html>
```

Dans `settings.py`, dans `TEMPLATES`, mets `"DIRS": [BASE_DIR / "templates"]`.

### 2. Brancher les vues d'authentification de Django

`config/urls.py` :

```python
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("django.contrib.auth.urls")),   # login, logout, password_*
    path("accounts/", include("accounts.urls")),               # signup (à créer)
    path("", include("tickets.urls")),                         # chapitre 06
]
```

Dans `settings.py` :

```python
LOGIN_URL = "login"
LOGIN_REDIRECT_URL = "ticket_list"
LOGOUT_REDIRECT_URL = "login"
```

Template `templates/registration/login.html` :

```html
{% extends "base.html" %}
{% block content %}
<h1>Connexion</h1>
<form method="post">{% csrf_token %}{{ form.as_p }}<button class="btn btn-primary">Se connecter</button></form>
{% endblock %}
```

### 3. Inscription (`accounts/forms.py`, `views.py`, `urls.py`)

Avec un modèle utilisateur personnalisé, il faut **aussi** un formulaire d'inscription adapté :

```python
# accounts/forms.py
from django.contrib.auth.forms import UserCreationForm
from .models import User

class SignUpForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "email")
```

```python
# accounts/views.py
from django.contrib.auth import login
from django.shortcuts import redirect, render
from .forms import SignUpForm

def signup(request):
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()          # rôle = CLIENT par défaut
        login(request, user)
        return redirect("ticket_list")
    return render(request, "registration/signup.html", {"form": form})
```

```python
# accounts/urls.py
from django.urls import path
from . import views

urlpatterns = [path("signup/", views.signup, name="signup")]
```

Template `registration/signup.html` : même structure que `login.html` avec le titre « Inscription ».

> **Sécurité** : l'inscription publique ne doit **jamais** laisser choisir le rôle. Seul un admin promeut quelqu'un agent (via l'admin Django).

### 4. Les rôles côté code (`accounts/permissions.py`)

```python
from django.contrib.auth.mixins import UserPassesTestMixin

class StaffRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_authenticated and self.request.user.is_staff_member
```

Utilisation dans une vue basée sur une classe : `class MaVue(StaffRequiredMixin, ListView): ...`.
Pour les vues-fonctions, utilise `@login_required` et teste `request.user.is_staff_member`, en renvoyant `PermissionDenied` sinon.

### 5. Administration des utilisateurs (`accounts/admin.py`)

```python
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (("Helpdesk", {"fields": ("role",)}),)
    list_display = ("username", "email", "role", "is_active")
    list_filter = ("role", "is_active")
```

Dans l'admin, tu peux maintenant passer un utilisateur en « Agent ».

## Points de contrôle

- [ ] Tu peux t'inscrire, te déconnecter, te reconnecter
- [ ] Un nouvel inscrit a le rôle « Client »
- [ ] Dans l'admin, tu changes un rôle en « Agent » et le nom affiche `(Agent)` dans la barre

## À toi de jouer

1. Crée trois comptes (client, agent, admin) : tu les utiliseras pour tester les chapitres suivants.
2. Ajoute une page « Mon profil » protégée par `@login_required` qui permet de modifier l'email.
3. Cherche dans la doc Django comment imposer des règles de mot de passe plus strictes (`AUTH_PASSWORD_VALIDATORS`).

## Commit

```
feat: inscription, connexion et rôles utilisateur
```
