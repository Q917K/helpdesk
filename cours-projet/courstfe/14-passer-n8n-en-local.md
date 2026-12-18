# Chapitre 14 : Passer n8n en local (Docker)

## Ce qu'on va faire (en mots simples)

Dans environ deux mois, tu veux faire tourner **n8n chez toi** (ou sur ton serveur) plutôt que dans le Cloud. Bonne nouvelle : **Django ne change presque pas**. Il appelle une adresse ; il suffit de **changer cette adresse** dans `.env`.

Ce chapitre explique :
1. lancer n8n avec Docker
2. déplacer ton workflow du Cloud vers le local
3. gérer les **points délicats** (clé de chiffrement, accès réseau, sauvegardes)

## Les notions

### Ce qui change et ce qui ne change pas

| Élément | Change ? |
|---|---|
| Code Django | **Non** |
| Contrat JSON (`reply`, `escalate`) | **Non** |
| `N8N_WEBHOOK_URL` dans `.env` | **Oui** : nouvelle adresse |
| Credentials (clé IA, Header Auth) | **Oui** : à recréer dans le n8n local |
| Hébergement de n8n | **Oui** : c'est toi qui le gères |

### La clé de chiffrement `N8N_ENCRYPTION_KEY`
n8n **chiffre tes credentials** avec cette clé. Si tu la perds ou si elle change, **tous tes credentials deviennent illisibles**. Génère-la **une fois**, garde-la **dans un gestionnaire de mots de passe**, et mets-la dans `.env` (jamais sur GitHub).

### Les volumes (encore)
Sans volume, **tout est perdu** quand le conteneur est supprimé. n8n stocke ses workflows et credentials dans `/home/node/.n8n` : ce dossier **doit** être sur un volume.

### Qui doit pouvoir joindre qui ?
- **Django → n8n** : Django doit pouvoir atteindre l'adresse du webhook
- **n8n → Django** : seulement si tu ajoutes plus tard des outils côté Django

Cas courants :

| Situation | `N8N_WEBHOOK_URL` |
|---|---|
| Django et n8n sur le même PC (dev) | `http://localhost:5678/webhook/helpdesk` |
| Django dans Docker, n8n dans Docker (même Compose) | `http://n8n:5678/webhook/helpdesk` (le **nom du service** sert d'adresse) |
| Django en ligne, n8n chez toi | **à éviter tel quel** : il faut exposer n8n sur Internet en HTTPS (voir plus bas) |

### Le piège « localhost »
Dans un conteneur, `localhost` désigne **le conteneur lui-même**, pas ton PC. C'est la source n°1 de « ça ne marche pas » avec Docker.

## Les options (arbitrage)

| Option | Avantages | Inconvénients |
|---|---|---|
| **A. n8n et Django en local sur ton PC** | Simple, gratuit, parfait pour développer | L'app en ligne ne peut pas l'atteindre ; PC allumé requis |
| **B. n8n sur un VPS à côté de Django** | Tout est en ligne, même réseau, rien à exposer publiquement | Tu administres un serveur |
| **C. n8n chez toi, exposé via un tunnel** (ex. Cloudflare Tunnel) | Pas besoin de VPS | Plus fragile, dépend de ta connexion et de ton PC |

**Plus simple :** A pour le développement. **Le plus propre pour la production :** B.

## Étapes

1. **Branche** : `git switch -c feature/ch14-n8n-local`
2. **Générer** une `N8N_ENCRYPTION_KEY` et la sauvegarder.
3. **Ajouter le service `n8n`** à ton `docker-compose.yml`, le lancer.
4. **Ouvrir** http://localhost:5678 et créer le compte propriétaire.
5. **Exporter** le workflow depuis le Cloud, **l'importer** en local.
6. **Recréer les credentials** (clé IA, Header Auth avec **la même valeur** que `N8N_API_KEY`).
7. **Activer** le workflow, noter l'URL de production locale.
8. **Changer** `N8N_WEBHOOK_URL` dans `.env`, tester le chat.
9. **Versionner** le workflow exporté dans le dépôt (`n8n/helpdesk-assistant.json`), sans secret.

## Comment savoir que ça marche

- http://localhost:5678 affiche n8n
- `docker compose down` puis `up -d` : workflow et credentials sont **toujours là**
- Un test PowerShell sur la nouvelle URL renvoie `reply` / `escalate`
- Le chat de Django fonctionne avec la nouvelle URL, **sans modifier le code**

## À toi de jouer

Arrête n8n (`docker compose stop n8n`) et pose une question dans le chat. Tu dois voir **le message d'excuse** et le bouton « Créer un ticket » (la gestion d'erreur du chapitre 09 fonctionne). Puis relance n8n.

## Le code

### Générer la clé de chiffrement

```powershell
python -c "import secrets; print(secrets.token_hex(32))"
```

Mets le résultat dans `.env` :

```env
N8N_ENCRYPTION_KEY=la-valeur-generee
```

### `docker-compose.yml` : ajouter le service n8n

```yaml
services:
  db:
    # ... inchangé ...

  n8n:
    image: docker.n8n.io/n8nio/n8n
    restart: unless-stopped
    ports:
      - "5678:5678"
    environment:
      N8N_ENCRYPTION_KEY: ${N8N_ENCRYPTION_KEY}
      GENERIC_TIMEZONE: Europe/Brussels
      TZ: Europe/Brussels
    volumes:
      - n8n_data:/home/node/.n8n

volumes:
  pgdata:
  n8n_data:
```

*Explication :*
- `restart: unless-stopped` : n8n redémarre tout seul après un redémarrage de la machine
- `${N8N_ENCRYPTION_KEY}` : Compose lit la valeur dans ton fichier `.env`
- `n8n_data:/home/node/.n8n` : **le volume qui conserve tes workflows et credentials**
- `ports` : n8n est accessible sur http://localhost:5678

```powershell
docker compose up -d n8n
```

### Exporter et importer le workflow

- **Cloud** : ouvre le workflow → menu `…` → **Download**
- **Local** : *Workflows* → **Import from file**

Les credentials ne sont **pas** exportées : tu dois les recréer.

### `.env` après la bascule

```env
N8N_WEBHOOK_URL=http://localhost:5678/webhook/helpdesk
N8N_API_KEY=la-meme-cle-que-dans-le-header-auth-local
```

*Rappel :* l'URL de **test** contient `webhook-test`, l'URL de **production** contient `webhook`. Utilise la seconde, avec le workflow **activé**.

### Sauvegarder

```powershell
# exporte tous les workflows dans un dossier
docker compose exec n8n n8n export:workflow --all --output=/home/node/.n8n/backup/
```

Et sauvegarde **N8N_ENCRYPTION_KEY** dans ton gestionnaire de mots de passe : sans elle, un backup de la base ne sert à rien.

## Sécurité si tu exposes n8n à Internet

- **Toujours en HTTPS** (via un reverse proxy ou un tunnel)
- Garde l'authentification **Header Auth** sur le webhook
- Ne laisse **pas** le port 5678 ouvert sans protection
- Mets à jour l'image régulièrement (`docker compose pull`)

## Commit

```powershell
git add docker-compose.yml .env.example n8n/helpdesk-assistant.json
git commit -m "feat: n8n en local via Docker Compose"
git push -u origin feature/ch14-n8n-local
```

Avant de commiter le JSON du workflow, **ouvre-le et cherche** toute clé ou URL privée.
