# Module 1 : Introduction aux bases de données

Cours IBM DB0211EN (edX) — *Django Application Development with SQL and Databases*

## Objectifs du module

- Définir données et bases de données
- Écrire des requêtes SQL de base (SELECT, INSERT, UPDATE, DELETE)
- Décrire les bases relationnelles, leurs cas d'usage et leurs limites
- Comprendre entités, attributs, modèle entité-relation (ER), clé primaire
- Définir les bases non relationnelles (NoSQL)
- Décrire les avantages des bases cloud

---

## 1. Données, base de données, SGBD

- **Donnée** : collection de faits (mots, nombres, images).
- **Base de données** : collection de données conçue pour l'entrée, le stockage, la recherche et la modification.
- **SGBD (DBMS)** : ensemble de programmes qui crée et maintient la base. On y interroge les données par des **requêtes** (querying).
- Deux grandes familles : **relationnelles (RDBMS, SQL)** et **non relationnelles (NoSQL)**.
- Critères de choix : type/structure des données, mécanismes de requête, latence, vitesse de transaction, usage prévu.

## 2. Bases relationnelles

- Données en **tables** (lignes = enregistrements, colonnes = attributs), liées par des colonnes communes (ex. `Customer ID` entre une table Client et une table Transaction).
- Langage : **SQL**.
- Différence avec un tableur : volumes bien plus grands, relations entre tables, types de données imposés, moins de redondance, plus de cohérence et d'intégrité, accès contrôlé.
- Exemples : IBM Db2, MS SQL Server, MySQL, Oracle, PostgreSQL. Cloud (DBaaS) : Amazon RDS, Google Cloud SQL, Db2 on Cloud, Oracle Cloud, SQL Azure.

**Avantages**

| Avantage | Détail |
|---|---|
| Jointures | Créer de l'information en reliant plusieurs tables |
| Flexibilité | Ajouter colonnes/tables, renommer, à chaud avec SQL |
| Redondance réduite | Une info client n'apparaît qu'une fois |
| Sauvegarde / reprise | Export/import faciles, miroir continu dans le cloud |
| ACID | Atomicité, Cohérence, Isolation, Durabilité |

**Cas d'usage** : OLTP (transactions à haut débit), entrepôts de données (OLAP, BI), IoT (base légère).

**Limites** : peu adapté au semi-structuré/non structuré ; migration entre deux SGBDR nécessite des schémas identiques ; longueur de champ limitée (données trop longues non stockées).

## 3. Bases non relationnelles (NoSQL = « Not only SQL »)

Schéma flexible, stockage « libre », né du cloud, de l'IoT, des réseaux sociaux et du big data. Fait pour la vitesse, la flexibilité et la mise à l'échelle.

| Type | Principe | Bon pour | Moins adapté à | Exemples |
|---|---|---|---|---|
| Clé-valeur | Paires clé/valeur | Sessions, préférences, cache, recommandations temps réel | Requêtes sur valeurs, relations | Redis, Memcached, DynamoDB |
| Document | Un document par enregistrement | E-commerce, dossiers médicaux, CRM, analytique | Recherches complexes, transactions multi-opérations | MongoDB, DocumentDB, CouchDB, Cloudant |
| Colonnes | Cellules groupées en familles de colonnes | Écritures lourdes, séries temporelles, IoT, météo | Requêtes complexes/variables | Cassandra, HBase |
| Graphe | Nœuds + relations | Réseaux sociaux, détection de fraude, recommandations | Gros volumes de transactions | Neo4j, CosmosDB |

**Relationnel vs NoSQL**

- Schéma rigide vs agnostique (non structuré accepté)
- SGBDR commerciaux coûteux vs NoSQL sur matériel bon marché
- ACID natif en relationnel, généralement pas en NoSQL
- Technologie mature vs plus récente
- NoSQL : architecture distribuée / scale-out sur plusieurs centres de données

## 4. Concepts de base de données

- **Modèle relationnel** : le plus répandu, car il offre l'indépendance logique, physique et de stockage des données.
- **Modèle ER** : outil de conception des bases relationnelles. Entité = rectangle, attribut = ovale.
- **Entité** → devient une **table** ; **attribut** → devient une **colonne**.
- Exemple bibliothèque : livre, auteur, liste d'auteurs, emprunteur, prêt, exemplaire.
- **Types de données courants** : `CHAR` (longueur fixe), `VARCHAR` (variable), `INTEGER`, `DECIMAL`, `DATE`/`TIMESTAMP`.
- **Clé primaire** : identifie une ligne de façon unique (évite les doublons).
- **Clé étrangère** : clé primaire d'une autre table, crée le lien entre tables.

---

## 5. Instructions SQL de base

### SELECT (DML : Data Manipulation Language)

```sql
SELECT * FROM book;                       -- toutes les colonnes
SELECT book_id, title FROM book;          -- sous-ensemble de colonnes
SELECT book_id, title FROM book WHERE book_id = 'B1';
```

- Le résultat s'appelle **result set** (table de résultat).
- `WHERE` exige un **prédicat** (vrai / faux / inconnu).
- Opérateurs de comparaison : `=`, `>`, `<`, `>=`, `<=`, `<>` (différent).

### COUNT, DISTINCT, LIMIT

```sql
SELECT COUNT(*) FROM medals;
SELECT COUNT(country) FROM medals WHERE country = 'CANADA';
SELECT DISTINCT country FROM medals WHERE medaltype = 'GOLD';
SELECT * FROM medals WHERE year = 2018 LIMIT 5;
```

### INSERT

```sql
INSERT INTO author (author_id, lastname, firstname, email, city, country)
VALUES ('A1', 'Chong', 'Raul', 'rfc@ibm.com', 'Toronto', 'CA');
```

- Le nombre de valeurs doit égaler le nombre de colonnes listées.
- Plusieurs lignes en un `INSERT` possible selon le SGBD (**pas dans SQLite** : une ligne à la fois).

### UPDATE

```sql
UPDATE author SET lastname = 'KATTA', firstname = 'LAKSHMI' WHERE author_id = 'A2';
```

> Sans `WHERE`, **toutes** les lignes sont modifiées.

### DELETE

```sql
DELETE FROM author WHERE author_id IN ('A2', 'A3');
```

> Sans `WHERE`, **toutes** les lignes sont supprimées.

---

## 6. Leçon bonus : SQL au-delà des bases (optionnelle, non notée)

### CREATE TABLE (DDL : Data Definition Language)

```sql
CREATE TABLE author (
  author_id CHAR(2) PRIMARY KEY NOT NULL,
  lastname  VARCHAR(15) NOT NULL,
  firstname VARCHAR(15) NOT NULL,
  email     VARCHAR(40),
  city      VARCHAR(15),
  country   CHAR(2)
);
```

- `PRIMARY KEY` interdit les doublons ; `NOT NULL` interdit les valeurs vides.

### ALTER, DROP, TRUNCATE

```sql
ALTER TABLE author ADD COLUMN telephone_number BIGINT;
ALTER TABLE author ALTER COLUMN telephone_number SET DATA TYPE CHAR(20);
ALTER TABLE author DROP COLUMN telephone_number;
DROP TABLE author;                 -- supprime la table et ses données
TRUNCATE TABLE author IMMEDIATE;   -- vide la table, irréversible
```

- Attention : changer le type d'une colonne déjà remplie échoue si les données sont incompatibles.
- `TRUNCATE` est plus rapide qu'un `DELETE` sans `WHERE`.
- Syntaxe `TRUNCATE ... IMMEDIATE` propre à Db2.

### ORDER BY

```sql
SELECT title FROM book ORDER BY title;        -- croissant (défaut)
SELECT title FROM book ORDER BY title DESC;   -- décroissant
SELECT title, pages FROM book ORDER BY 2;     -- par numéro de colonne
```

### JOIN

- Combine les lignes de plusieurs tables via une colonne commune (clé primaire d'une table = clé étrangère de l'autre).
- Pour 3 tables ou plus, on enchaîne les jointures (ex. emprunteur → prêt → exemplaire).
- **INNER JOIN** : uniquement les lignes avec correspondance. **OUTER JOIN** : inclut aussi des lignes sans correspondance.

---

## 7. Aide-mémoire (cheat sheet)

| Commande | Rôle | Exemple |
|---|---|---|
| `SELECT` / `FROM` | Lire des colonnes d'une table | `SELECT c1, c2 FROM t;` |
| `WHERE` | Filtrer | `... WHERE condition;` |
| `ORDER BY` | Trier | `... ORDER BY c1 ASC;` |
| `GROUP BY` | Grouper | `SELECT c1, COUNT(*) FROM t GROUP BY c1;` |
| `HAVING` | Filtrer des groupes | `... GROUP BY c1 HAVING COUNT(*) > 1;` |
| `INSERT INTO` | Ajouter | `INSERT INTO t (c1, c2) VALUES (v1, v2);` |
| `UPDATE` | Modifier | `UPDATE t SET c1 = v1 WHERE cond;` |
| `DELETE FROM` | Supprimer | `DELETE FROM t WHERE cond;` |
| `INNER JOIN` | Lignes en correspondance des 2 tables | `... t1 INNER JOIN t2 ON t1.c = t2.c;` |
| `LEFT JOIN` | Tout à gauche + correspondances à droite | idem |
| `RIGHT JOIN` | Tout à droite + correspondances à gauche | idem |
| `FULL JOIN` | Toutes les lignes des deux tables | idem |
| `DISTINCT` | Valeurs uniques | `SELECT DISTINCT c1 FROM t;` |
| `COUNT / SUM / AVG / MAX / MIN` | Fonctions d'agrégation | `SELECT SUM(c1) FROM t;` |

## 8. Points à retenir

- SQL gère les données structurées des bases relationnelles.
- Les instructions de base : `CREATE TABLE`, `INSERT`, `SELECT`, `UPDATE`, `DELETE`.
- Entité-relation : entités → tables, attributs → colonnes.
- Le `WHERE` est indispensable dans `UPDATE` et `DELETE` pour ne pas toucher toutes les lignes.
- Relationnel = rigueur et ACID ; NoSQL = flexibilité et échelle.

## Travaux pratiques et quiz du module

Labs (SQL Skills Network, hors ligne ici) : *Relational Data Concepts*, *Basics of SQL SELECT Statement*, *INSERT, UPDATE, and DELETE*, plus des quiz (Practice Quiz 1 et 2, Graded Quiz 1 et 2) non repris ici.
