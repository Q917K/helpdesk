# Importe l'interface d'administration de Django.
from django.contrib import admin
# Importe les modèles à afficher. Le modèle s'appelle `category` dans models.py ;
# l'alias Category donne un nom conventionnel dans ce fichier.
from .models import category as Category, Ticket, TicketMessage


# Enregistre le modèle de catégorie pour le rendre accessible dans l'administration.
admin.site.register(Category)
# Enregistre le modèle des messages de tickets dans l'administration.
admin.site.register(TicketMessage)



# Enregistre Ticket avec les options d'affichage personnalisées définies dans TicketAdmin.
@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    # Colonnes affichées dans la liste des tickets de l'administration.
    list_display = ('id', 'title', 'category', 'status', 'created_at', 'updated_at')
    # Filtres proposés dans la barre latérale.
    list_filter = ('status', 'category')
    # Champs utilisés par la recherche dans l'administration.
    search_fields = ('title', 'description')