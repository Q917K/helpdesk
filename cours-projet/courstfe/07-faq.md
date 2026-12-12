# Chapitre 07 : FAQ

## Objectif

Une FAQ consultable avec recherche, administrable par les agents. Elle servira aussi de **base de connaissances** à l'assistant IA (chapitres 08 à 10).

## Concepts

- Lecture **publique** (ou au moins pour tout connecté), écriture **réservée** aux agents via l'admin Django.
- Recherche simple avec `icontains` + `Q` (équivalent SQL : `WHERE question LIKE '%mot%' OR answer LIKE '%mot%'`).
- Ne publier que `is_published=True`.

## Étapes

```powershell
git switch -c feature/ch07-faq
```

### 1. Administration (`faq/admin.py`)

```python
from django.contrib import admin
from .models import Category, FAQEntry

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    search_fields = ("name",)

@admin.register(FAQEntry)
class FAQEntryAdmin(admin.ModelAdmin):
    list_display = ("question", "category", "is_published", "updated_at")
    list_filter = ("category", "is_published")
    search_fields = ("question", "answer")
```

### 2. Une fonction de recherche réutilisable (`faq/services.py`)

On l'isole : la vue FAQ **et** l'assistant l'utiliseront.

```python
from django.db.models import Q
from .models import FAQEntry

def search_faq(query: str, limit: int = 5):
    qs = FAQEntry.objects.filter(is_published=True)
    words = [w for w in query.split() if len(w) > 2]
    if not words:
        return qs.none()
    cond = Q()
    for w in words:
        cond |= Q(question__icontains=w) | Q(answer__icontains=w)
    return qs.filter(cond).distinct()[:limit]
```

C'est volontairement simple. Les limites (pas de pertinence, pas de synonymes) sont discutées en bas du chapitre.

### 3. Vues et URL (`faq/views.py`, `faq/urls.py`)

```python
from django.shortcuts import render
from .models import Category, FAQEntry
from .services import search_faq

def faq_list(request):
    q = request.GET.get("q", "").strip()
    entries = search_faq(q, limit=50) if q else FAQEntry.objects.filter(is_published=True).select_related("category")
    return render(request, "faq/faq_list.html", {"entries": entries, "q": q})
```

```python
# faq/urls.py
from django.urls import path
from . import views
urlpatterns = [path("", views.faq_list, name="faq_list")]
```

Dans `config/urls.py` : `path("faq/", include("faq.urls"))`.

### 4. Template (`templates/faq/faq_list.html`)

Un formulaire GET avec le champ `q`, puis les entrées en accordéon Bootstrap :

```html
{% for e in entries %}
<details class="mb-2">
  <summary><strong>{{ e.question }}</strong>
    {% if e.category %}<span class="badge text-bg-secondary">{{ e.category }}</span>{% endif %}</summary>
  <div class="mt-2">{{ e.answer|linebreaks }}</div>
</details>
{% empty %}<p>Aucun résultat.</p>{% endfor %}
```

### 5. Suggérer la FAQ avant de créer un ticket (bonus utile)

Sur la page « Nouveau ticket », avant d'envoyer, propose les 3 FAQ les plus proches du titre. Simple version : un lien « Consulter la FAQ avant de créer un ticket » vers `/faq/`.

## Points de contrôle

- [ ] Un agent crée 5 entrées dans l'admin
- [ ] La recherche trouve une entrée par un mot de la question **ou** de la réponse
- [ ] Une entrée non publiée n'apparaît pas

## À toi de jouer

1. Ajoute un tri : catégories par ordre alphabétique puis entrées par `updated_at`.
2. Écris le SQL équivalent de `search_faq("mot de passe")` et compare avec `print(qs.query)` dans le shell.
3. **Réflexion** : que se passe-t-il si l'utilisateur écrit « j'ai oublié mon mdp » ? Pourquoi cette recherche ne le trouve pas ? (On en reparle au chapitre 09.)

## Pour aller plus loin (plus tard)

- PostgreSQL permet la **recherche plein texte** (`SearchVector`, `SearchRank`), bien meilleure : on la voit après le chapitre 11.
- Recherche par **embeddings** (vecteurs) : hors périmètre ici.

## Commit

```
feat: FAQ avec recherche et administration
```
