from django.urls import path

from . import views

app_name = "loja"
urlpatterns = [
    path("loja/", views.catalogo, name="catalogo"),
    path("conta/", views.biblioteca, name="biblioteca"),
    path("conta/entrar/", views.entrar, name="entrar"),
    path("conta/criar/", views.registar, name="registar"),
    path("conta/sair/", views.sair, name="sair"),
    path("conta/email/", views.email_recuperacao, name="email_recuperacao"),
    path("conta/recuperar/", views.recuperar, name="recuperar"),
    path("conta/recuperar/enviado/", views.recuperar_enviado, name="recuperar_enviado"),
    path("conta/recuperar/concluido/", views.recuperar_concluido, name="recuperar_concluido"),
    path("conta/recuperar/<uidb64>/<token>/", views.recuperar_confirmar, name="recuperar_confirmar"),
    path("loja/comprar/<slug:slug>/", views.comprar, name="comprar"),
    path("loja/confirmar/<uuid:pk>/", views.confirmar, name="confirmar"),
    path("conta/pdf/<uuid:pk>/", views.descarregar, name="descarregar"),
]
