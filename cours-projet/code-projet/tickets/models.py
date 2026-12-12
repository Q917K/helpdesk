# Importe les champs et les classes nécessaires pour définir des modèles Django.
from django.db import models
# Donne accès aux réglages du projet, notamment au modèle utilisateur choisi.
from django.conf import settings

# Une catégorie sert à classer les tickets (par exemple : technique ou facturation).
class category(models.Model):
    # Nom de la catégorie ; il doit être unique et ne pas dépasser 100 caractères.
    name = models.CharField(max_length=100, unique=True)

    # Options complémentaires pour l'affichage du modèle dans Django.
    class Meta:
        # Définit le libellé au pluriel utilisé notamment dans l'administration.
        verbose_name_plural = "categories"


    def __str__(self):
        # Représentation lisible d'une catégorie dans l'administration et les logs.
        return self.name





# Un ticket représente une demande d'aide soumise par un utilisateur.
class Ticket(models.Model):
    # Valeurs possibles pour l'avancement du ticket (valeur stockée, libellé affiché).
    class Status (models.TextChoices):
        OPEN = "OPEN", "Open"
        IN_PROGRESS = "IN_PROGRESS", "En cours"
        CLOSED = "CLOSED", "Fermé"



    # Niveaux possibles pour l'importance du ticket.
    class Priority(models.TextChoices):
        LOW = "LOW", "Faible"
        MEDIUM = "MEDIUM", "Moyenne"
        HIGH = "HIGH", "Haute"

    # Titre court du ticket, limité à 200 caractères.
    title = models.CharField(max_length=200)
    # Description détaillée ; contrairement à CharField, le texte n'a pas de limite courte.
    description = models.TextField()
    # Enregistre un statut parmi ceux définis plus haut ; un ticket est ouvert par défaut.
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.OPEN
    )
    # Enregistre une priorité choisie ; la priorité moyenne est utilisée par défaut.
    priority = models.CharField(
        max_length=20, choices=Priority.choices, default=Priority.MEDIUM
    )
    # Relie le ticket à une catégorie. La relation est facultative.
    # Si la catégorie est supprimée, le ticket est conservé sans catégorie.
    category = models.ForeignKey(category, on_delete=models.SET_NULL, null=True, blank=True)
    # Date et heure de création, définies automatiquement une seule fois.
    created_at = models.DateTimeField(auto_now_add=True)
    # Date et heure mises à jour automatiquement à chaque modification du ticket.
    updated_at = models.DateTimeField(auto_now=True)
    # Utilisateur qui a créé le ticket, selon le modèle configuré dans AUTH_USER_MODEL.
    # Si cet utilisateur est supprimé, ses tickets sont également supprimés.
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="tickets_created"
    )
    # Agent éventuellement chargé du ticket. Ce lien peut rester vide.
    # Si l'agent est supprimé, le ticket reste présent et n'a plus d'agent assigné.
    # related_name permet d'obtenir ses tickets assignés via user.tickets_assigned.
    assigned_to = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="tickets_assigned"
    )


    # Options qui s'appliquent au modèle Ticket.
    class Meta:
        # Trie les tickets du plus récent au plus ancien ; le signe - indique l'ordre décroissant.
        ordering = ["-created_at"]

    def __str__(self):
        # Texte utilisé pour représenter le ticket, par exemple dans l'administration.
        return f"{self.title} - {self.status}"


# Un message appartient à une discussion liée à un ticket.
class TicketMessage(models.Model):
    # Ticket concerné. Supprimer le ticket supprime aussi ses messages.
    # related_name permet d'accéder aux messages via ticket.messages.
    ticket = models.ForeignKey(Ticket, on_delete=models.CASCADE, related_name="messages")
    # Utilisateur qui a envoyé le message ; le modèle utilisateur vient des réglages Django.
    # Supprimer cet utilisateur supprime également ses messages.
    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="ticket_messages"
    )
    # Contenu du message, pouvant contenir un texte de longueur importante.
    message = models.TextField()
    # Date et heure de création du message, attribuées automatiquement.
    created_at = models.DateTimeField(auto_now_add=True)

    # Options propres au modèle TicketMessage.
    class Meta:
        # Affiche les messages dans l'ordre chronologique, du plus ancien au plus récent.
        ordering = ["created_at"]

    def __str__(self):
        # Représentation lisible du message avec son expéditeur et le titre du ticket.
        return f"Message from {self.sender.username} on {self.ticket.title}"