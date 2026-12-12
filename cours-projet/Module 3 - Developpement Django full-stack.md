# Module 3 : Développement Django full-stack

Cours IBM DB0211EN (edX) — *Django Application Development with SQL and Databases*

## Objectifs du module

- Décrire les patterns MVC et MVT (Model-View-Template) de Django
- Décrire la structure d'une application web Django
- Créer et lancer une application Django simple
- Construire et personnaliser un site d'administration
- Créer des vues et les combiner avec des templates

---

## 1. Pattern MVC et MVT

**MVC** divise l'application en trois composants :

| Composant | Rôle |
|---|---|
| **Model** | Accède aux données et les manipule (SQL/ORM, logique métier), ne les présente pas |
| **View** | Présente les données (page web, UI mobile, JSON/XML) |
| **Controller** | Coordonne Model et View : route les requêtes, valide les entrées, demande le CRUD au Model, met à jour la View |

**MVT dans Django** : pas de Controller explicite, c'est **le serveur Django lui-même** qui joue ce rôle (routage via la configuration d'URL).

- **Model** : classes mappées sur des tables, CRUD via les API, logique métier possible dans les méthodes.
- **View** : fonction Python qui prend une requête web et produit une réponse (HTML, redirection, 404, XML, image…). Dit **quelles données** présenter.
- **Template** : fichier HTML + balises/variables Django. Dit **comment** présenter les données.

## 2. Créer une application Django

### Cycle de développement typique

1. Créer le **projet** (conteneur d'apps et de réglages)
2. Créer et ajouter une ou plusieurs **apps**
3. Développement : modèles, vues, mappage URL → vues, interface
4. Tests unitaires / système
5. Finition : site d'admin, bibliothèques front tierces
6. Déploiement (serveur on-premise ou cloud) et supervision

### Commandes et fichiers clés

```bash
django-admin startproject mysite        # crée le projet
cd mysite
python manage.py startapp onlinecourse  # crée l'app
```

| Fichier | Rôle |
|---|---|
| `manage.py` | Interface en ligne de commande (serveur, migrations…) |
| `settings.py` | Réglages du projet (`INSTALLED_APPS`, `DATABASES`…) |
| `urls.py` | Routage des URL (projet et app) |
| `admin.py` (app) | Site d'admin |
| `models.py` (app) | Modèles / ORM |
| `views.py` (app) | Vues |
| `apps.py` (app) | Classe de configuration de l'app |
| `migrations/` | Scripts de migration |

### Étapes

1. **Ajouter l'app** dans `settings.py` :
   ```python
   INSTALLED_APPS = [..., 'onlinecourse.apps.OnlinecourseConfig']
   ```
2. **Configurer la base** (optionnel) via le dictionnaire `DATABASES` (engine, name, user, password).
3. **Définir un modèle** (ex. `Course` avec `name`, `description`).
4. **Migrations** :
   ```bash
   python manage.py makemigrations onlinecourse
   python manage.py sqlmigrate onlinecourse 0001   # voir le SQL
   python manage.py migrate
   ```
5. **Vue simple** dans `onlinecourse/views.py` : reçoit un `HttpRequest`, renvoie un `HttpResponse`.
6. **URLConf de l'app** (`onlinecourse/urls.py`) :
   ```python
   urlpatterns = [ path(route='', view=views.course_list) ]
   ```
7. **Relier au projet** (`mysite/urls.py`) :
   ```python
   path('onlinecourse/', include('onlinecourse.urls'))
   ```
8. **Lancer** : `python manage.py runserver` → http://127.0.0.1:8000/onlinecourse/

## 3. Site d'administration Django

- Django sépare **éditeurs de contenu** (admin) et **utilisateurs** (site public).
- Créer l'admin :
  ```bash
  python manage.py createsuperuser
  ```
- **Enregistrer** les modèles dans `admin.py` :
  ```python
  admin.site.register(Course)
  admin.site.register(Instructor)
  ```
- Django génère les widgets selon les champs (case à cocher pour `Boolean`, saisie numérique pour `Integer`…).

### Personnalisation

| Besoin | Outil |
|---|---|
| Choisir/ordonner les champs du formulaire | `ModelAdmin` avec `fields = ['pub_date', 'name', 'description']` ; passé en 2e paramètre de `admin.site.register(Course, CourseAdmin)` |
| Éditer des objets liés sur le même formulaire | `admin.StackedInline` / `admin.TabularInline` (ex. `LessonInline`, `model = Lesson`, `extra = 5`) puis `inlines = [LessonInline]` dans `CourseAdmin` |
| Colonnes de la liste | `list_display = ('name', 'pub_date')` |
| Recherche | `search_fields` |
| Filtres | `list_filter` |

```python
class LessonInline(admin.StackedInline):
    model = Lesson
    extra = 5

class CourseAdmin(admin.ModelAdmin):
    fields = ['pub_date', 'name', 'description']
    inlines = [LessonInline]
    list_display = ('name', 'pub_date')
    list_filter = ['pub_date']
    search_fields = ['name', 'description']

admin.site.register(Course, CourseAdmin)
```

## 4. Vues Django

- Une vue prend une requête web (GET, POST, DELETE, …) et renvoie une réponse : chaîne, JSON/XML, page HTML ou **code d'erreur**.
- **Vue basée sur une fonction** : premier argument = objet `HttpRequest` (méthode, en-têtes, paramètres, payload en lecture seule) ; retourne un `HttpResponse`.
- **Mappage URL** dans `urls.py` : `path(route, view, name)`.
  - `name` permet de référencer l'URL ailleurs sans dépendre de la route.
  - `app_name` crée un espace de noms : `onlinecourse:course`.
- **Codes de statut** : `200` OK par défaut ; erreur via l'argument `status`, ex. `HttpResponse("Course not found", status=404)`.

## 5. Templates Django

- Un template = HTML statique + **balises** (`{% %}`) et **variables** (`{{ }}`) interprétées par le moteur de templates.
- **Organisation** : `onlinecourse/templates/onlinecourse/course_list.html`. Le second dossier `onlinecourse` sert d'**espace de noms** pour éviter les conflits entre apps.
- **Rendu avec un contexte** (objet de type dictionnaire fourni par la vue) :

```python
def index(request):
    courses = Course.objects.all()
    context = {'course_list': courses}
    return render(request, 'onlinecourse/course_list.html', context)
```

`render(request, template, context)` renvoie un `HttpResponse` avec le HTML généré.

```html
{% if course_list %}
  {% for course in course_list %}
    <h2>{{ course.name }}</h2>
    <p>{{ course.description }}</p>
  {% endfor %}
{% else %}
  <p>No courses are available.</p>
{% endif %}
```

- Notation pointée pour accéder aux attributs d'un objet.
- **Fichiers statiques** (CSS, médias, JS) : `{% load static %}` puis `{% static 'onlinecourse/style.css' %}` pour générer l'URL absolue.

---

## 6. Aide-mémoire (agrégats, tri, jointures)

| Méthode | Rôle | Exemple |
|---|---|---|
| `count()` | Compter | `MyModel.objects.count()` |
| `Sum` | Somme | `MyModel.objects.aggregate(Sum('field'))` |
| `Avg` | Moyenne | `MyModel.objects.aggregate(Avg('field'))` |
| `Max` / `Min` | Maximum / minimum | `MyModel.objects.aggregate(Max('field'))` |
| `order_by()` | Trier | `MyModel.objects.order_by('field')` |
| `order_by('-field')` | Tri décroissant | `MyModel.objects.order_by('-field')` |
| `select_related` | Jointure interne | `MyModel.objects.select_related('related_model')` |
| `prefetch_related` | Jointure externe gauche (selon le cours) | `MyModel.objects.prefetch_related('related_model')` |
| `many_to_many` | Accès Many-to-Many | `obj.many_to_many_field.all()` |
| `filter(ForeignKey)` | Jointure conditionnelle | `MyModel.objects.filter(related_model__isnull=True)` |

*(Imports : `from django.db.models import Sum, Avg, Max, Min`.)*

## 7. Points à retenir

- Django = **MVT** : le serveur joue le rôle de contrôleur ; la vue choisit les données, le template choisit l'affichage.
- Structure : projet → apps ; fichiers clés `manage.py`, `settings.py`, `urls.py`, `models.py`, `views.py`, `admin.py`.
- Cycle : `makemigrations` → `migrate` → vue → URL → `runserver`.
- Admin : `createsuperuser`, `admin.site.register`, `ModelAdmin`, inlines, `list_display`, `search_fields`, `list_filter`.
- Une vue peut renvoyer un code d'erreur ; `render()` combine template et contexte.

## Travaux pratiques du module (hors ligne ici)

*Create Your First Django App and Deploy using Docker*, *Django Admin Site*, *Views and Templates* ; plus quiz.
