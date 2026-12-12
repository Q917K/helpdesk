# Importe l'interface d'administration de Django.
from django.contrib import admin
# Importe le modèle utilisateur personnalisé de l'application accounts.
from .models import User
# Importe l'interface d'administration prévue pour les utilisateurs Django.
from django.contrib.auth.admin import UserAdmin




# Enregistre User avec une configuration d'administration personnalisée.
@admin.register(User)
# Réutilise les fonctions d'affichage et de gestion fournies par UserAdmin.
class CustomUserAdmin(UserAdmin):
    # Affiche les champs supplémentaires dans l'administration.
    # Conserve les groupes de champs standards de UserAdmin, puis ajoute le rôle.
    fieldsets = UserAdmin.fieldsets + (
        (None, {'fields': ('role',)}),
    )
    # Permet de filtrer les utilisateurs par rôle dans l'administration.
    list_filter = UserAdmin.list_filter + ('role',)