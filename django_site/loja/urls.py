from django.urls import path

from . import views

app_name = "loja"
urlpatterns = [
    path("loja/", views.catalogo, name="catalogo"),
    path("conta/", views.biblioteca, name="biblioteca"),
    path("conta/entrar/", views.entrar, name="entrar"),
    path("conta/criar/", views.registar, name="registar"),
    path("conta/sair/", views.sair, name="sair"),
    path("loja/comprar/<slug:slug>/", views.comprar, name="comprar"),
    path("loja/confirmar/<uuid:pk>/", views.confirmar, name="confirmar"),
    path("conta/pdf/<uuid:pk>/", views.descarregar, name="descarregar"),
]
