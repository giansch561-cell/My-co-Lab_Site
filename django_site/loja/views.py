from functools import wraps

from django.conf import settings
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.views import LoginView, LogoutView
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST, require_safe, require_http_methods

from . import paypal
from .models import Compra, Produto


def sandbox(view):
    @wraps(view)
    def ver(request, *args, **kwargs):
        if not settings.MYCOLAB_LOJA_SANDBOX:
            raise Http404
        return view(request, *args, **kwargs)
    return ver


cliente = login_required(login_url="loja:entrar")

entrar = sandbox(LoginView.as_view(template_name="loja/entrar.html", next_page="loja:biblioteca"))
sair = sandbox(LogoutView.as_view(next_page="loja:catalogo"))


@sandbox
@never_cache
def registar(request):
    if request.user.is_authenticated:
        return redirect("loja:biblioteca")
    formulario = UserCreationForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and formulario.is_valid():
        login(request, formulario.save())
        return redirect("loja:catalogo")
    return render(request, "loja/registar.html", {"form": formulario})


@sandbox
def catalogo(request):
    return render(request, "loja/catalogo.html", {
        "secao": "loja",
        "produtos": Produto.objects.filter(ativo=True).exclude(pdf="").order_by("pk"),
    })


@sandbox
@cliente
@never_cache
def biblioteca(request):
    compras = Compra.objects.filter(cliente=request.user, pago_em__isnull=False)
    return render(request, "loja/biblioteca.html", {
        "secao": "biblioteca",
        "compras": compras.select_related("produto").order_by("-pago_em"),
    })


@sandbox
@cliente
@require_POST
def comprar(request, slug):
    produto = get_object_or_404(Produto, slug=slug, ativo=True)
    if not produto.pdf or not produto.pdf.storage.exists(produto.pdf.name):
        raise Http404
    compra, _ = Compra.objects.get_or_create(
        cliente=request.user, produto=produto, defaults={"valor": produto.preco},
    )
    if compra.pago_em:
        return redirect("loja:biblioteca")
    if not compra.pedido_paypal:
        retorno = request.build_absolute_uri(reverse("loja:confirmar", args=[compra.pk]))
        cancelamento = request.build_absolute_uri(reverse("loja:catalogo") + "?cancelado=1")
        try:
            pedido, aprovacao = paypal.criar_pedido(compra, retorno, cancelamento)
        except paypal.ErroPayPal:
            return render(request, "loja/erro.html", status=502)
        Compra.objects.filter(pk=compra.pk, pedido_paypal__isnull=True).update(
            pedido_paypal=pedido, aprovacao_paypal=aprovacao,
        )
        compra.refresh_from_db()
    return redirect(compra.aprovacao_paypal)


@sandbox
@cliente
@never_cache
@require_http_methods(["GET", "HEAD", "POST"])
def confirmar(request, pk):
    compra = get_object_or_404(
        Compra.objects.select_related("produto"), pk=pk, cliente=request.user,
        pedido_paypal__isnull=False,
    )
    if compra.pago_em:
        return redirect("loja:biblioteca")
    if request.method == "POST":
        try:
            captura = paypal.confirmar_pagamento(compra)
        except paypal.ErroPayPal:
            return render(request, "loja/confirmar.html", {"compra": compra, "erro": True}, status=502)
        Compra.objects.filter(pk=compra.pk, pago_em__isnull=True).update(
            captura_paypal=captura, pago_em=timezone.now(),
        )
        return redirect("loja:biblioteca")
    if request.GET.get("token") != compra.pedido_paypal:
        raise Http404
    return render(request, "loja/confirmar.html", {"compra": compra})


@sandbox
@cliente
@never_cache
@require_safe
def descarregar(request, pk):
    compra = get_object_or_404(
        Compra.objects.select_related("produto"), pk=pk, cliente=request.user,
        pago_em__isnull=False,
    )
    try:
        ficheiro = compra.produto.pdf.open("rb")
    except (OSError, ValueError) as erro:
        raise Http404 from erro
    return FileResponse(ficheiro, as_attachment=True, filename=f"{compra.produto.slug}.pdf",
                        content_type="application/pdf")
