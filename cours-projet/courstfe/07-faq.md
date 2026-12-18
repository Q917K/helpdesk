# Chapitre 07 : La FAQ

## Ce qu'on va faire (en mots simples)

Une **FAQ** (Foire Aux Questions) est une liste de questions et de réponses. Elle sert deux fois :

1. **Aux utilisateurs** : ils trouvent une réponse sans ouvrir de ticket
2. **À l'assistant IA** (chapitres 09-10) : avant d'appeler l'agent, Django **cherche dans la FAQ** les entrées qui ressemblent à la question, et les envoie à l'IA. Ainsi l'IA répond avec **tes** réponses plutôt qu'en inventant.

Ce chapitre construit :
- une page **liste de la FAQ avec une barre de recherche**
- une **fonction de recherche** réutilisable (`search_faq`)
- la gestion des entrées **par l'admin** (pas besoin de pages de création)

## Les notions

### Pourquoi une « fonction de service » ?
La recherche dans la FAQ sera utilisée à **deux endroits** : la page FAQ et le chat. Plutôt que de l'écrire deux fois, on la met dans un fichier à part, `faq/services.py`. C'est une habitude de rangement : les **vues** parlent au navigateur, les **services** font le travail.

### Chercher avec l'ORM : `filter` et `Q`
- `FAQEntry.objects.filter(is_published=True)` : seulement les publiées
- `question__icontains="mot"` : « la question **contient** ce mot, sans tenir compte des majuscules » (le `i` veut dire *insensitive*)
- `Q(...) | Q(...)` : un **OU** (le `|` veut dire « ou »)

### Limiter le nombre de résultats
`[:5]` à la fin garde les 5 premiers. Important pour l'IA : on ne lui envoie pas toute la FAQ, seulement le plus pertinent.

## Étapes

1. **Branche** : `git switch -c feature/ch07-faq`
2. **Écrire `search_faq`** dans `faq/services.py`.
3. **Écrire la vue** liste + recherche, l'URL, le template.
4. **Remplir la FAQ** par l'admin avec 5 à 10 vraies questions.
5. **Tester** la recherche avec un mot présent dans une réponse.

## Comment savoir que ça marche

- `/faq/` affiche les entrées publiées uniquement
- `/faq/?q=mot` ne garde que celles qui contiennent le mot
- Une entrée décochée « is published » disparaît de la page

## À toi de jouer

Dans le shell Django (`python manage.py shell`), teste ta fonction :

```python
from faq.services import search_faq
search_faq("mot de passe")
```

Observe les résultats. Puis essaie un mot absent : tu dois obtenir une liste vide, pas une erreur.

## Le code

### `faq/services.py`

```python
from django.db.models import Q
from .models import FAQEntry


def search_faq(query, limit=5):
    entries = FAQEntry.objects.filter(is_published=True)
    query = (query or "").strip()
    if not query:
        return entries[:limit]
    words = [w for w in query.split() if len(w) > 2]
    condition = Q()
    for word in words:
        condition |= Q(question__icontains=word) | Q(answer__icontains=word)
    return entries.filter(condition)[:limit]
```

*Explication, ligne par ligne :*
- `(query or "").strip()` : si `query` est `None`, on prend `""` ; `strip()` retire les espaces autour.
- Si la recherche est vide : on renvoie les premières entrées.
- `words = [...]` : on découpe la phrase en mots et on **ignore les mots trop courts** (« de », « le »), qui matcheraient presque tout.
- `condition = Q()` puis `|=` : on construit « le mot 1 est dans la question OU dans la réponse, OU le mot 2… ».
- `[:limit]` : on garde au plus `limit` résultats.

*Limite honnête :* c'est une recherche simple, pas intelligente (pas de synonymes). Au chapitre 11, tu pourras la remplacer par la recherche plein texte de PostgreSQL.

### `faq/views.py`

```python
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from .services import search_faq


@login_required
def faq_list(request):
    query = request.GET.get("q", "")
    entries = search_faq(query, limit=50)
    return render(request, "faq/faq_list.html", {"entries": entries, "q": query})
```

*Explication :* `request.GET.get("q", "")` lit ce qui est écrit après le `?q=` de l'adresse, ou `""` si absent.

### `faq/urls.py`

```python
from django.urls import path
from . import views

urlpatterns = [
    path("", views.faq_list, name="faq_list"),
]
```

Dans `config/urls.py` : `path("faq/", include("faq.urls")),`

### `templates/faq/faq_list.html`

```html
{% extends "base.html" %}
{% block content %}
<h1 class="h4 mb-3">FAQ</h1>
<form method="get" class="d-flex gap-2 mb-3">
  <input class="form-control" name="q" value="{{ q }}" placeholder="Rechercher...">
  <button class="btn btn-primary">Chercher</button>
</form>
<div class="accordion" id="faq">
  {% for e in entries %}
  <div class="accordion-item">
    <h2 class="accordion-header">
      <button class="accordion-button collapsed" data-bs-toggle="collapse" data-bs-target="#e{{ e.pk }}">
        {{ e.question }}
      </button>
    </h2>
    <div id="e{{ e.pk }}" class="accordion-collapse collapse" data-bs-parent="#faq">
      <div class="accordion-body">{{ e.answer|linebreaks }}</div>
    </div>
  </div>
  {% empty %}
  <p class="text-muted">Aucun résultat.</p>
  {% endfor %}
</div>
<script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js"></script>
{% endblock %}
```

*Explication :* l'« accordéon » est un composant Bootstrap : cliquer sur une question déplie la réponse. Le script Bootstrap en bas fait fonctionner l'ouverture/fermeture.

## Commit

```powershell
git add .
git commit -m "feat: page FAQ avec recherche et service search_faq"
git push -u origin feature/ch07-faq
```
