from django.conf import settings


def loja_sandbox(request):
    return {"loja_sandbox": settings.MYCOLAB_LOJA_SANDBOX}
