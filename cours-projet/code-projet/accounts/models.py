from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):   #model prefait d'user par django, on l'heritera pour ajouter des champs
    class Roles(models.TextChoices):   #les types d'utilisateur qu'on a 
        ADMIN = "ADMIN", "Admin"
        AGENT = "AGENT", "Agent"
        CLIENT = "CLIENT", "Client"


    role = models.CharField(
        max_length=10, choices=Roles.choices, default=Roles.CLIENT
        )  #le role de l'utilisateur


    @property
    def is_agent(self):
        return self.role in (self.Roles.AGENT, self.Roles.ADMIN)  #si l'utilisateur est un agent ou un admin


    
    