# Module 4 : Consolider et déployer son application Django

Cours IBM DB0211EN (edX) — *Django Application Development with SQL and Databases*

## Objectifs du module

- Créer des vues basées sur des classes et des vues génériques
- Comparer vues fonctions et vues classes
- Définir authentification et autorisation, utiliser l'objet `User` de Django
- Intégrer Bootstrap dans les templates
- Expliquer la gestion des fichiers statiques
- Expliquer le déploiement sur serveur web et sur le cloud

---

## 1. Vues basées sur des classes (CBV) et vues génériques

**Pourquoi les CBV ?** Les vues-fonctions sont simples mais difficiles à étendre ou réutiliser. Les CBV améliorent l'extensibilité et la réutilisation. Dans les deux cas, une vue reste **un appelable Python** (une fonction).

### Vue basée sur une classe

```python
from django.views import View
from django.http import HttpResponse

class CourseView(View):
    def get(self, request):
        course = Course.objects.first()
        return HttpResponse(f"<h1>{course.name}</h1>")
```

```python
# urls.py : on utilise as_view()
path('course/', views.CourseView.as_view(), name='course')
```

- On sous-classe `View` et on implémente `get()`, `post()`, etc.
- `as_view()` renvoie un appelable ; la requête passe par `dispatch()`, qui appelle la méthode HTTP correspondante.

### Vues génériques

Classes prêtes à l'emploi pour les tâches courantes :

| Vue | Usage |
|---|---|
| `ListView` | Liste d'objets |
| `DetailView` | Détail d'un objet |
| `FormView` | Formulaire |
| Vues de dates | Données datées |
| `CreateView` / `UpdateView` / `DeleteView` | Créer / modifier / supprimer |

```python
class CourseView(generic.DetailView):
    model = Course
    template_name = 'onlinecourse/course_detail.html'
```

Deux lignes suffisent pour afficher un cours.

### Comparatif

| | Vue fonction | Vue classe |
|---|---|---|
| **Pour** | Simple, explicite, facile à comprendre ; bien pour un cas très spécifique | Réutilisable, extensible, méthodes par verbe HTTP, vues génériques |
| **Contre** | Difficile à étendre ; `if` pour gérer les méthodes HTTP | Héritage plus dur à lire ; code implicite (il faut lire le source) |

## 2. Authentification et autorisation

- **Authentification** : valider l'identité (identifiant/mot de passe, OTP SMS/email, SSO, biométrie).
- **Autorisation** : après authentification, vérifier les droits d'accès aux ressources (rôles, groupes).
- Le modèle `User` gère l'authentification (username, password, email…) et collabore avec `Group` et `Permission` pour l'autorisation. On peut l'étendre (ex. `Instructor`, `Learner`).

### Connexion (login)

- Formulaire HTML en **POST** (champ username, champ password masqué) vers la vue de login.

```python
from django.contrib.auth import authenticate, login, logout

def login_request(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(username=username, password=password)  # None si invalide
        if user is not None:
            login(request, user)
            return redirect('onlinecourse:index')
```

- À la connexion, Django crée une **session** (ID unique, stocké côté navigateur dans un cookie). `request.session` = données de session ; si non authentifié → pas d'ID et session vide.

### Déconnexion

```python
logout(request)
```

### Inscription (registration)

- Formulaire POST vers la vue d'inscription, qui appelle `User.objects.create_user(...)`, puis connecte l'utilisateur et redirige vers l'index.

### Autorisation : User, Permission, Group

- 4 permissions par défaut par modèle : **View, Add, Change, Delete**.
- **Group** : regrouper des utilisateurs ayant les mêmes droits.
  - Ex. groupe `Instructors` : add/change/delete/view sur `Course` ; groupe `Learners` : view seulement.
  - Ajouter un utilisateur au groupe lui donne les droits automatiquement.
- Gestion la plus simple via le site d'admin (ou par API).

## 3. Bootstrap

- Framework front-end libre qui fournit des templates HTML/CSS prêts à l'emploi.
- **Intégration simple** : lien CDN dans le `<head>` du template (ou `base.html`).

```html
<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
<script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.min.js"></script>  <!-- fin du body -->
```

### Composants vus en cours

| Composant | Classes principales |
|---|---|
| Barre de navigation | `navbar`, `navbar-nav`, `nav-item`, `nav-link` (+ classes de couleur / responsive) |
| Formulaire inline (connexion) | `form-inline`, `form-control`, `btn btn-primary`, `btn btn-link` |
| Conteneur | `container` (largeur fixe) ou `container-fluid` (pleine largeur) |
| Cartes | `card`, `card-body`, `card-title`, `card-text` ; groupées dans `card-deck` (grille à hauteur égale) |
| Tableau | `table` avec `thead`, `tbody`, `tr`, `td` |

Exemple : afficher chaque cours en carte (image, titre, description), et une liste d'étudiants dans un tableau.

## 4. Fichiers statiques

### En développement

- Créer un dossier `static/` dans chaque app, avec un **sous-dossier au nom de l'app** (`static/onlinecourse/...`) pour l'espace de noms (même principe que pour les templates).
- Dossiers supplémentaires : `STATICFILES_DIRS` dans `settings.py`.
- `STATICFILES_FINDERS` : `AppDirectoriesFinder` (fichiers des apps) et `FileSystemFinder` (autres dossiers) localisent les fichiers.

### En déploiement

L'app `django.contrib.staticfiles` collecte tout en un seul endroit :

```python
# settings.py
STATIC_URL = '/static/'                                  # préfixe d'URL
STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles')      # dossier de collecte
STATICFILES_DIRS = [os.path.join(BASE_DIR, 'static')]    # sources additionnelles
```

```bash
python manage.py collectstatic    # copie vers STATIC_ROOT
python manage.py findstatic <fichier>   # cherche un fichier statique
```

- Les fichiers sont servis à `host/static/onlinecourse/course.css` (préfixe `STATIC_URL` + chemin dans `STATIC_ROOT`).
- Utilisation dans un template :
  ```html
  {% load static %}
  <link href="{% static 'onlinecourse/css/style.css' %}" rel="stylesheet">
  <img src="{% static 'onlinecourse/img/logo.png' %}" alt="Logo">
  ```
- Prérequis `settings.py` : `'django.contrib.staticfiles'` dans `INSTALLED_APPS` ; `'APP_DIRS': True` dans `TEMPLATES`.

## 5. Déployer une app Django

`runserver` = serveur de développement minimal, **pas pour la production**.

### Interfaces serveur web

| Interface | Particularités | Serveurs |
|---|---|---|
| **WSGI** | Standard Python serveur ↔ appli, synchrone uniquement ; fichier `wsgi.py` (appelable `application`) créé par `startproject` | Gunicorn, uWSGI, Apache + mod_wsgi |
| **ASGI** | Supporte le code asynchrone ; fichier `asgi.py` | Daphne, Hypercorn, Uvicorn |

### Options d'hébergement cloud

1. **VM** : installer OS minimal (Ubuntu), Python, Apache… et configurer à la main
2. **PaaS** (ex. Heroku) : on pousse le code sur leur dépôt Git, déploiement automatique
3. **Conteneurs** : Docker + orchestration (Kubernetes / K8s) ; **IBM Cloud Code Engine** supprime la charge opérationnelle

Bases officiellement supportées : **PostgreSQL, MariaDB, MySQL, Oracle, SQLite** (auto-gérées ou DBaaS).

### Bonnes pratiques « production-ready »

- Base de production robuste (PostgreSQL/MySQL), **pas SQLite** (faible concurrence)
- **Identifiants en variables d'environnement**, jamais en dur
- **HTTPS**
- Fichiers statiques/médias sur un stockage cloud ou un **CDN**
- **Load balancer** (Django est stateless)
- **Scalabilité horizontale** (plus d'instances/conteneurs)
- **Supervision et logs** d'erreurs

---

## 6. Aide-mémoire (cheat sheet)

| Élément | Exemple |
|---|---|
| `ListView` | `class MyListView(ListView): model = MyModel; template_name = '...'; context_object_name = 'object_list'` |
| `DetailView` | `model`, `template_name`, `context_object_name='object'`, `pk_url_kwarg='my_model_id'` (défaut `pk`) |
| `CreateView` / `UpdateView` | `model`, `template_name`, `fields = '__all__'` (ou liste) |
| `DeleteView` | `model`, `template_name`, `success_url = '/success-url/'` |
| Vue fonction simple | `def my_view(request): return HttpResponse("Hello, World!")` |
| Rendu de template | `return render(request, 'my_template.html', {'variable': value})` |
| Redirection | `return redirect('url_name_or_path')` |
| Formulaire | `if request.method == 'POST': ... else: ...` |
| Paramètre d'URL | `def my_param_view(request, param): ...` |
| Protéger une vue | `@login_required` (`from django.contrib.auth.decorators import login_required`) |
| Collecte statique | `python manage.py collectstatic` + `STATIC_ROOT` |

## 7. Points à retenir

- Vues fonction et classe sont toutes deux des fonctions Python ; les vues génériques réduisent le code.
- Authentification (qui es-tu ?) ≠ autorisation (que peux-tu faire ?) ; `User` + `Permission` + `Group`.
- Bootstrap via CDN : navbar, container, card/card-deck, table.
- Statiques : sous-dossier au nom de l'app, `collectstatic` pour la production.
- Production : WSGI/ASGI, base robuste, secrets en variables d'environnement, HTTPS, CDN, load balancer.

## Travaux pratiques du module (hors ligne ici)

*Class-based and Generic Views*, *Django Authentication*, *Bootstrap Integration* ; plus quiz.
