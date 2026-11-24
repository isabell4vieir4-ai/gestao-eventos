# adaptadores.py — NOVO: regras do login com Google (biblioteca django-allauth)
from allauth.account.adapter import DefaultAccountAdapter
from allauth.socialaccount.adapter import DefaultSocialAccountAdapter


class AdaptadorConta(DefaultAccountAdapter):
    def is_open_for_signup(self, request):
        # fecha o cadastro por e-mail/senha do allauth: só entra com o Google (ou pelo login já existente)
        return False


class AdaptadorSocial(DefaultSocialAccountAdapter):
    def is_open_for_signup(self, request, sociallogin):
        # mas o cadastro pelo Google fica aberto: qualquer pessoa pode criar a sua conta
        return True
