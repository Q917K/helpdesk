# Fournit les champs et les options de modèles Django.
from django.db import models
# Fournit uuid4, utilisé pour créer des identifiants uniques de session.
import uuid
# Cet import de models est répété plus bas ; le doublon est conservé tel quel.
from django.db import models




# Une conversation avec l'assistant.
class Chatsession(models.Model):
    # Identifiant unique de la session ; Django le génère automatiquement.
    # primary_key=True en fait la clé primaire, et editable=False le masque des formulaires.
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    # Date et heure de création, définies une seule fois à l'enregistrement.
    created_at = models.DateTimeField(auto_now_add=True)
    # Date et heure mises à jour automatiquement à chaque modification.
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        # Affiche l'identifiant UUID sous forme de texte.
        return str(self.id)



# Un message envoyé par l'utilisateur ou généré par l'assistant.
class chatmessage(models.Model):
    # Choix possibles pour l'expéditeur du message.
    class sender(models.TextChoices):
        # Valeur stockée en base, puis libellé affiché à l'utilisateur.
        USER = "USER", "User"
        ASSISTANT = "ASSISTANT", "Assistant"

    # Lien vers la session ; supprimer une session supprime ses messages.
    session = models.ForeignKey(
        Chatsession, on_delete=models.CASCADE, related_name="messages"
    )
    # Expéditeur choisi parmi les valeurs définies dans sender.choices.
    sender = models.CharField(max_length=20, choices=sender.choices)
    # Contenu textuel du message.
    message = models.TextField()
    # Date et heure du message, attribuées automatiquement à la création.
    created_at = models.DateTimeField(auto_now_add=True)

    # Options complémentaires du modèle de message.
    class Meta:
        # Trie les messages du plus ancien au plus récent.
        ordering = ["created_at"]