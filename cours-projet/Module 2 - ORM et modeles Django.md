# Module 2 : ORM, faire le pont entre le monde réel et le modèle relationnel

Cours IBM DB0211EN (edX) — *Django Application Development with SQL and Databases*

## Objectifs du module

- Définir Django et son rôle ; définir la programmation orientée objet (POO)
- Expliquer l'importance d'un framework ORM, citer des outils ORM courants
- Comparer le paradigme SQL et le paradigme objet
- Expliquer les concepts clés de l'ORM, ses avantages et inconvénients
- Convertir un diagramme entité-relation en modèles Django
- Faire du CRUD avec les API de modèles Django
- Accéder à des objets liés et les supprimer

---

## 1. Introduction à Django

- Framework web Python, **open source**, de haut niveau, pattern **MVC**. Objectif : développement rapide et réutilisation du code.
- Slogan : « *batteries included* » : beaucoup de fonctions prêtes à l'emploi.
- Permet de construire des CMS, réseaux sociaux, applications métier, sites d'actualité.

| Fonction intégrée | Détail |
|---|---|
| ORM | Modèles de données définis en classes Python |
| Moteur de templates | Sépare logique métier et présentation |
| Interface d'administration | Générée automatiquement à partir des modèles |
| Sécurité | Protection XSS, CSRF, injection SQL, hachage de mots de passe, sessions |
| Authentification / autorisation | Comptes, connexion, permissions fines |
| Formulaires | Validation intégrée |
| Extensible | « Apps » / paquets réutilisables (ex. localisation avec gettext, Django Simple Captcha) |
| Tests | Unitaires, d'intégration, fonctionnels, avec test runner et fixtures |

- Architecture **shared-nothing / stateless** : chaque instance serveur est autonome, donc facile à mettre à l'échelle.
- **Indépendant de la plateforme** (portabilité de Python), déployable sur presque tous les clouds.
- Communauté active ; sites connus : Instagram (à l'origine), Spotify, YouTube, Washington Post.

## 2. Analyse et conception orientées objet (OOAD)

- **Objet** : données (propriétés) + comportements (méthodes).
- **Classe** : modèle (blueprint) d'objet ; un **objet/instance** est créé par **instanciation** (ex. la classe `Patient`, l'instance Nia Patel).
- On peut décomposer un système en objets qui interagissent, ce qui permet à plusieurs développeurs de travailler en parallèle.
- **Diagramme de classes** (UML structurel) : chaque boîte = une classe avec ses attributs ; montre aussi les relations.
- **Héritage** : une sous-classe reprend propriétés et méthodes du parent et peut en ajouter (ex. `Nurse`, `Doctor`, `Technician` héritent de `MedicalPersonnel`, `Specialist` hérite de `Doctor`).

## 3. Object-Relational Mapping (ORM)

### Le problème : SQL à la main dans le code

Il faut assembler des requêtes SQL, les exécuter via l'API de la base (connexion → `cursor` → `execute` → `fetchone`), puis mapper à la main chaque colonne vers un attribut d'objet.

```python
import sqlite3
conn = sqlite3.connect("db.sqlite3")
cur = conn.cursor()
cur.execute("INSERT INTO learner (...) VALUES (...)")
cur.execute("SELECT * FROM learner")
row = cur.fetchone()
```

### SQL vs POO

| Aspect | SQL | POO |
|---|---|---|
| Entités | Tables, lignes, colonnes | Classes, objets, attributs |
| Relations | `JOIN`, `FOREIGN KEY` | Héritage, association, agrégation |
| CRUD | Instructions DML (`INSERT`, `UPDATE`, `DELETE`) | Méthodes |

### L'ORM

Bibliothèque qui convertit des **lignes en objets** et des **objets en lignes**. Le développeur ne manipule que des objets, pas de SQL. Exemple : une jointure de 3 tables devient « trouver le cours par nom, puis lister ses learners ».

**Outils ORM** : Python → Django Model, SQLAlchemy ; Java → Hibernate, OpenJPA ; JavaScript → Sequelize, TypeORM.

| Avantages | Inconvénients |
|---|---|
| Les classes définissent la base | SQL et POO restent deux modèles différents : le mapping peut échouer |
| Pas besoin d'écrire du SQL | Couplage fort : un changement de base impacte la logique applicative |
| Une seule interface pour plusieurs SGBD | Débogage plus difficile (détails cachés) |
| Livraison plus rapide | Performance : couche de traduction en plus, SQL pas forcément optimisé |

## 4. Modèles Django

**Principe** : un modèle = une table ; un objet = une ligne ; un champ = une colonne. Tables et schéma sont générés automatiquement.

```python
from django.db import models

class User(models.Model):
    first_name = models.CharField(max_length=30)     # -> VARCHAR(30)
    last_name = models.CharField(max_length=30)
    dob = models.DateField(null=True)                # -> DATE
```

- Paramètres de champ courants : `max_length`, `null`, `blank`, `default`, `primary_key`.
- Créer les tables : `python manage.py makemigrations` puis `python manage.py migrate`.

### Relations

| Relation | Mise en œuvre | Exemple |
|---|---|---|
| **One-to-One** | `OneToOneField` (agit comme clé étrangère) | `Instructor` ↔ `User` |
| **Many-to-One** | `ForeignKey` du côté « plusieurs » | `Project` → `Course` |
| **Many-to-Many** | `ManyToManyField` sur un seul des deux modèles | `Course` ↔ `Learner` |

- Many-to-Many : placer le champ dans le modèle **le plus souvent modifié** (ex. `Course`).
- Besoin d'infos sur la relation (ex. date d'inscription) → **modèle intermédiaire** avec l'argument `through` (ex. `Enrollment`).

### Héritage de modèles (3 cas)

| Type | Usage |
|---|---|
| **Multi-table** | Chaque modèle a sa propre table ; équivaut à un One-to-One implicite |
| **Classe de base abstraite** | Le parent ne contient que des infos communes, pas de table propre |
| **Proxy model** | Modifie le comportement Python sans changer les champs |

Schéma de l'exemple : `User` (table de base) → `Learner` et `Instructor` héritent ; `Course` en Many-to-Many avec `Learner` (via `Enrollment`) et `Instructor` ; `Project` en Many-to-One vers `Course`.

## 5. CRUD avec les modèles Django

### Create

```python
course = Course(name="cloud app dev", description="...")
course.save()                       # INSERT
project = Project(name="p1", course=course)   # référence de clé étrangère
project.save()
```

### Read : `QuerySet` et Manager

- Un **QuerySet** = collection d'enregistrements. On le construit via le **Manager** du modèle, nommé `objects` par défaut (accessible via la classe, pas via l'instance).

```python
Course.objects.all()                                   # SELECT *
Instructor.objects.filter(is_full_time=False)          # WHERE
Instructor.objects.exclude(is_full_time=False)         # inverse
Instructor.objects.exclude(is_full_time=False).filter(total_learners__gt=30000, first_name__startswith="J")
Instructor.objects.get(first_name="John")              # un seul objet
Course.objects.filter(instructors__first_name="John")  # jointure automatique via __
```

- `filter` et `exclude` renvoient un QuerySet, donc on peut les **enchaîner** (équivalent de `AND`).
- Lookups : `exact`, `iexact`, `contains`, `startswith`, `endswith`, `in`, `gt`, `lt`, … (champ + `__` + expression).

### Update

```python
learner.dob = date(1985, 3, 16)
learner.save()                  # UPDATE
course.learners.add(another_learner)
```

### Delete

```python
obj.delete()          # sur un objet ou un QuerySet
```

## 6. Objets liés

- On ne définit la relation que d'un côté (**forward / explicite**) ; Django crée automatiquement l'accès inverse (**backward / implicite**).
  - `learner.user` (forward) ↔ `user.learner` (backward)
  - Héritage : accès au parent via `user_ptr`
  - `project.course` ↔ `course.project_set.all()`
  - `course.instructors.all()` ↔ `instructor.course_set.all()`
- **Options `on_delete`** (sur la clé étrangère) :

| Option | Effet quand le cours est supprimé |
|---|---|
| `CASCADE` (défaut) | Supprime aussi les projets liés |
| `PROTECT` | Interdit la suppression si des projets existent |
| `SET_NULL` | Garde les projets, clé mise à `NULL` (nécessite `null=True`) |
| `SET_DEFAULT` / `SET(...)` | Réaffecte à un cours par défaut/autre |
| `DO_NOTHING` | Rien (déconseillé : objets orphelins) |

- Méthodes pour manipuler les ensembles liés : `add()`, `create()`, `remove()`, `clear()`, `set()`.

---

## 7. Aide-mémoire Django ORM

| Méthode | Rôle | Exemple |
|---|---|---|
| `models.Model` | Définir un modèle | `class MyModel(models.Model): field1 = models.CharField(max_length=100)` |
| `makemigrations` / `migrate` | Créer les tables | `python manage.py makemigrations` ; `python manage.py migrate` |
| `all()` | Tous les objets | `MyModel.objects.all()` |
| `filter()` | Filtrer | `MyModel.objects.filter(field2__gt=5)` |
| `get()` | Un seul objet | `MyModel.objects.get(field1="value")` |
| `save()` | Créer / mettre à jour | `obj = MyModel(field1="v", field2=5); obj.save()` |
| `delete()` | Supprimer | `obj.delete()` |
| `obj.related_model` | Accès direct à l'objet lié | |
| `obj.model_set.all()` | Accès inverse (ForeignKey) | |
| `related__field` | Filtrer sur un champ lié | `filter(related_model__field="value")` |
| `exact` / `iexact` | Égalité / sans casse | `field__iexact="value"` |
| `contains`, `startswith`, `endswith` | Sous-chaîne, début, fin | `field__contains="value"` |
| `in` | Dans une liste | `field__in=["a","b"]` |
| `gt` / `lt` | Supérieur / inférieur | `field__gt=5`, `field__lt=10` |

## 8. Points à retenir

- POO et SQL modélisent différemment les données ; l'ORM fait le pont.
- Dans Django : modèle → table, champ → colonne, objet → ligne ; les tables sont générées automatiquement.
- Trois relations : One-to-One, Many-to-One (`ForeignKey`), Many-to-Many (avec `through` si besoin).
- CRUD sans SQL : `save()`, `objects.all/filter/get`, `delete()`.
- Les relations se définissent d'un seul côté ; Django crée l'accès inverse. `on_delete` décide du sort des objets liés.

## Travaux pratiques du module (hors ligne ici)

*Create Your First Django Model*, *(Optionnel) Create a Standalone Django ORM Project Template*, *CRUD on Django Model Objects*, *Query Spanning Relationships* ; plus lecture *ORM Tools* et quiz.
