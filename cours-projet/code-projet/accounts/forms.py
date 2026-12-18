from django.contrib.auth.forms import UserCreationForm
from .model import User



class SignUpForm(UserCreationForm):
    class Meta:
        model = User
        fields = ('username', 'email')