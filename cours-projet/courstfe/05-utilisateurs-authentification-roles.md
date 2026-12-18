# Chapitre 05 : Utilisateurs, connexion et rôles

## Ce qu'on va faire (en mots simples)

Pour l'instant, ton site n'a ni page de connexion ni page d'inscription. On va les ajouter, et surtout décider **qui a le droit de voir quoi**.

Trois types de personnes :
- **Client** : voit seulement **ses** tickets
- **Agent** : voit **tous** les tickets
- **Admin** : voit tout, et gère le site

Pour cela il faut comprendre 3 choses :
1. **Authentification** = « qui es-tu ? » (identifiant + mot de passe)
2. **Autorisation** = « as-tu le droit de faire ça ? » (selon le rôle)
3. **Session** = comment le site te **reconnaît** de page en page (un petit cookie)

Bonne nouvelle : Django fait presque tout l'authentification tout seul. On branche ses pages de connexion, et on écrit seulement l'inscription.

## Les notions

### Les URLs : un plan de routage
Un fichier `urls.py` répond à « **quand quelqu'un demande telle adresse, quelle fonction répond ?** ».

```python
path("login/", vue_de_connexion)
```
= « si l'adresse est `/login/`, appelle `vue_de_connexion` ».

### Une vue
Une **vue** reçoit la demande du navigateur (`request`) et renvoie une **réponse** (une page). Deux styles :
- **fonction** : simple, on écrit tout
- **classe générique** (`CreateView`, `ListView`…) : Django fournit le gros du travail, tu règles quelques paramètres

### Un template
Un fichier HTML avec des **trous**. Django les remplit :
- `{{ ticket.title }}` : affiche une valeur
- `{% if user.is_agent %} ... {% endif %}` : condition
- `{% for t in tickets %} ... {% endfor %}` : boucle
- `{% extends "base.html" %}` : « je reprends la mise en page de `base.html` »

### Un formulaire (`forms.py`)
Décrit **les champs à saisir** et **vérifie** les réponses (mot de passe assez long, etc.). Django en génère le HTML.

### Les protections d'accès
- `@login_required` (sur une fonction) ou `LoginRequiredMixin` (sur une classe) : « il faut être connecté ». Sinon redirection vers la page de connexion.
- Un test de rôle : « il faut être agent ».

### Le jeton CSRF
Dans **chaque formulaire** qui envoie des données (POST), on ajoute `{% csrf_token %}`. C'est un code secret qui prouve que le formulaire vient bien de **ton** site et pas d'un site malveillant.

## Étapes

1. **Branche** : `git switch -c feature/ch05-auth`
2. **Dossier de templates** : crée `templates/` à la racine du projet, puis dis à Django où il est (réglage `TEMPLATES → DIRS`).
3. **Page de base** `templates/base.html` : barre de navigation + zone de contenu, réutilisée partout.
4. **Brancher les pages de connexion de Django** : une ligne dans `config/urls.py`.
5. **Écrire les 2 templates de connexion** : `registration/login.html`, `registration/signup.html`.
6. **Écrire l'inscription** : un formulaire + une vue + une URL dans `accounts`.
7. **Régler les redirections** après connexion/déconnexion dans `settings.py`.
8. **Tester** : créer un compte, se déconnecter, se reconnecter.

## Comment savoir que ça marche

- `/accounts/signup/` permet de créer un compte (rôle `client` par défaut)
- `/accounts/login/` connecte, et te renvoie à la liste des tickets
- La barre de navigation affiche ton nom et un bouton « Se déconnecter »
- Un visiteur non connecté qui va sur une page protégée est renvoyé vers la connexion

## À toi de jouer

Ajoute un champ « email » obligatoire dans le formulaire d'inscription, et vérifie dans l'admin qu'il est bien enregistré.

## Le code

### Réglage des templates (`config/settings.py`)

Dans `TEMPLATES`, remplace `"DIRS": []` par :

```python
"DIRS": [BASE_DIR / "templates"],
```

*Explication :* Django cherchera aussi les templates dans le dossier `templates/` à la racine.

### Redirections (`config/settings.py`)

```python
LOGIN_URL = "login"
LOGIN_REDIRECT_URL = "ticket_list"
LOGOUT_REDIRECT_URL = "login"
```

*Explication :* si quelqu'un doit se connecter → page `login` ; après connexion → liste des tickets ; après déconnexion → page de connexion. (Ce sont des **noms** d'URLs, pas des adresses.)

### `config/urls.py`

```python
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("accounts.urls")),
    path("accounts/", include("django.contrib.auth.urls")),
]
```

*Explication :*
- `include("accounts.urls")` : « pour les adresses qui commencent par `accounts/`, regarde dans le fichier d'URLs de l'app `accounts` ».
- `django.contrib.auth.urls` : **toutes les pages de connexion toutes faites** (login, logout, changement de mot de passe…).

### `accounts/forms.py`

```python
from django.contrib.auth.forms import UserCreationForm
from .models import User


class SignUpForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "email")
```

*Explication :* on reprend le formulaire d'inscription de Django (`UserCreationForm`) en lui disant d'utiliser **ton** modèle `User` et de demander `username` et `email`. Les mots de passe sont déjà gérés (saisie double, vérification de solidité).

### `accounts/views.py`

```python
from django.contrib.auth import login
from django.shortcuts import redirect, render
from .forms import SignUpForm


def signup(request):
    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("ticket_list")
    else:
        form = SignUpForm()
    return render(request, "registration/signup.html", {"form": form})
```

*Explication, étape par étape :*
- Si la demande est un **POST** (le formulaire vient d'être envoyé) : on remplit le formulaire avec ce qui a été saisi.
- `form.is_valid()` : Django vérifie tout (champs remplis, mot de passe correct…).
- Si c'est bon : `form.save()` crée l'utilisateur, `login(...)` le connecte tout de suite, et `redirect(...)` l'envoie à la liste des tickets.
- Sinon (premier affichage, **GET**) : formulaire vide. S'il y a des erreurs, la page est réaffichée **avec** les messages d'erreur.

### `accounts/urls.py`

```python
from django.urls import path
from . import views

urlpatterns = [
    path("signup/", views.signup, name="signup"),
]
```

*Explication :* `name="signup"` donne un **nom** à l'adresse : dans les templates on écrit `{% url 'signup' %}` au lieu de l'adresse en dur.

### `templates/base.html`

```html
<!doctype html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{% block title %}Helpdesk{% endblock %}</title>
  <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
</head>
<body class="bg-light">
<nav class="navbar navbar-expand bg-white border-bottom mb-4">
  <div class="container">
    <a class="navbar-brand" href="{% url 'ticket_list' %}">Helpdesk</a>
    <div class="ms-auto d-flex gap-3 align-items-center">
      {% if user.is_authenticated %}
        <a href="{% url 'faq_list' %}">FAQ</a>
        <a href="{% url 'chat' %}">Assistant</a>
        <span class="text-muted">{{ user.username }}</span>
        <form method="post" action="{% url 'logout' %}" class="m-0">
          {% csrf_token %}
          <button class="btn btn-sm btn-outline-secondary">Se déconnecter</button>
        </form>
      {% else %}
        <a href="{% url 'login' %}">Connexion</a>
        <a href="{% url 'signup' %}">Inscription</a>
      {% endif %}
    </div>
  </div>
</nav>
<main class="container">
  {% block content %}{% endblock %}
</main>
</body>
</html>
```

*Explication :* `{% block content %}` est un **emplacement vide** que les autres pages remplissent. La déconnexion est un **formulaire POST** (pas un simple lien) : c'est obligatoire dans les versions récentes de Django. Les URLs `ticket_list`, `faq_list`, `chat` n'existent pas encore : elles seront ajoutées aux chapitres 06, 07 et 10. **Tant qu'elles manquent, la page plante** : mets-les en commentaire pour l'instant si tu veux tester tout de suite.

### `templates/registration/login.html`

```html
{% extends "base.html" %}
{% block content %}
<div class="col-md-5 mx-auto card card-body">
  <h1 class="h4 mb-3">Connexion</h1>
  <form method="post">
    {% csrf_token %}
    {{ form.as_p }}
    <button class="btn btn-primary">Se connecter</button>
  </form>
</div>
{% endblock %}
```

### `templates/registration/signup.html`

```html
{% extends "base.html" %}
{% block content %}
<div class="col-md-5 mx-auto card card-body">
  <h1 class="h4 mb-3">Créer un compte</h1>
  <form method="post">
    {% csrf_token %}
    {{ form.as_p }}
    <button class="btn btn-primary">S'inscrire</button>
  </form>
</div>
{% endblock %}
```

*Explication :* `{{ form.as_p }}` : Django écrit lui-même tous les champs du formulaire, un paragraphe par champ.

## Commit

```powershell
git add .
git commit -m "feat: inscription, connexion et template de base"
git push -u origin feature/ch05-auth
```
