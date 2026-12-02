from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm

User = get_user_model()


class LoginForm(AuthenticationForm):
    error_messages = {
        'invalid_login': 'E-mail/usuário ou senha incorretos.',
        'inactive': 'Esta conta está desativada.',
    }

    def __init__(self, request=None, *args, **kwargs):
        super().__init__(request, *args, **kwargs)
        self.fields['username'].label = 'E-mail ou usuário'
        self.fields['username'].widget.attrs['autocomplete'] = 'username'
        self.fields['password'].label = 'Senha'


class SignUpForm(UserCreationForm):
    class Meta:
        model = User
        fields = (
            'username',
            'email',
        )
        labels = {
            'username': 'Nome de usuário',
            'email': 'E-mail',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password1'].label = 'Senha'
        self.fields['password2'].label = 'Confirme a senha'

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('Este e-mail já está em uso.')
        return email
