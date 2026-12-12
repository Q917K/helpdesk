# Importe les outils Django pour créer le modèle et ses champs.
from django.db import models

# Une entrée de FAQ contient une question et sa réponse.
class FAQEntry(models.Model):
    # Texte de la question, limité à 255 caractères.
    question = models.CharField(max_length=255)
    # Réponse détaillée, sans limite courte de longueur.
    answer = models.TextField()
    # Indique si l'entrée est publiée ; les nouvelles entrées sont publiées par défaut.
    is_published = models.BooleanField(default=True)
    # Date et heure de création attribuées automatiquement une seule fois.
    created_at = models.DateTimeField(auto_now_add=True)


    # Options complémentaires pour l'affichage et le tri du modèle.
    class Meta:
        # Nom affiché au singulier dans l'administration Django.
        verbose_name = "FAQ Entry"
        # Nom affiché au pluriel dans l'administration Django.
        verbose_name_plural = "FAQ Entries"
        # Affiche les entrées les plus récentes en premier.
        ordering = ['-created_at']



    def __str__(self):
        # Représentation lisible de l'entrée, basée sur sa question.
        return self.question