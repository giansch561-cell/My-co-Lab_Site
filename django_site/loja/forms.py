from django import forms
from django.contrib.auth.forms import PasswordResetForm, UserCreationForm
from django.utils.translation import gettext_lazy as _


class RegistoClienteForm(UserCreationForm):
    email = forms.EmailField(label=_("E-mail de recuperação"), max_length=254)

    class Meta(UserCreationForm.Meta):
        fields = ("username", "email")


class EmailRecuperacaoForm(forms.Form):
    email = forms.EmailField(label=_("E-mail de recuperação"), max_length=254)
    palavra_passe_atual = forms.CharField(
        label=_("Palavra-passe atual"),
        widget=forms.PasswordInput(attrs={"autocomplete": "current-password"}),
        strip=False,
    )

    def __init__(self, utilizador, *args, **kwargs):
        super().__init__(*args, initial={"email": utilizador.email}, **kwargs)
        self.utilizador = utilizador

    def clean_palavra_passe_atual(self):
        palavra_passe = self.cleaned_data["palavra_passe_atual"]
        if not self.utilizador.check_password(palavra_passe):
            raise forms.ValidationError(_("A palavra-passe atual está incorreta."))
        return palavra_passe


class RecuperarPalavraPasseForm(PasswordResetForm):
    def get_users(self, email):
        return (
            utilizador for utilizador in super().get_users(email)
            if not utilizador.is_staff and not utilizador.is_superuser
        )
