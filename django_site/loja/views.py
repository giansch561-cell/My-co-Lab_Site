from functools import wraps

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import (
    LoginView, LogoutView, PasswordResetCompleteView, PasswordResetConfirmView,
    PasswordResetDoneView, PasswordResetView,
)
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from django.views.decorators.cache import never_cache
from django.views.decorators.debug import sensitive_post_parameters
from django.views.decorators.http import require_POST, require_safe, require_http_methods

from . import paypal
from .forms import EmailRecuperacaoForm, RecuperarPalavraPasseForm, RegistoClienteForm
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
recuperar = sandbox(PasswordResetView.as_view(
    form_class=RecuperarPalavraPasseForm,
    template_name="loja/recuperar.html",
    email_template_name="loja/emails/recuperar.txt",
    subject_template_name="loja/emails/assunto_recuperar.txt",
    success_url=reverse_lazy("loja:recuperar_enviado"),
    extra_context={
        "titulo_pagina": _("Recuperar palavra-passe"),
        "acao": _("Enviar ligação"),
    },
))
recuperar_enviado = sandbox(PasswordResetDoneView.as_view(
    template_name="loja/recuperar_estado.html",
    extra_context={
        "titulo_pagina": _("Pedido recebido"),
        "texto": _("Se existir uma conta de cliente com esse e-mail, será enviada uma ligação de recuperação."),
    },
))
recuperar_confirmar = sandbox(PasswordResetConfirmView.as_view(
    template_name="loja/recuperar.html",
    success_url=reverse_lazy("loja:recuperar_concluido"),
    extra_context={
        "titulo_pagina": _("Escolher nova palavra-passe"),
        "acao": _("Guardar palavra-passe"),
    },
))
recuperar_concluido = sandbox(PasswordResetCompleteView.as_view(
    template_name="loja/recuperar_estado.html",
    extra_context={
        "titulo_pagina": _("Palavra-passe atualizada"),
        "texto": _("Já se pode iniciar sessão com a nova palavra-passe."),
    },
))


@sandbox
@never_cache
@sensitive_post_parameters("password1", "password2")
def registar(request):
    if request.user.is_authenticated:
        return redirect("loja:biblioteca")
    formulario = RegistoClienteForm(request.POST if request.method == "POST" else None)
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
@never_cache
@require_http_methods(["GET", "HEAD", "POST"])
@sensitive_post_parameters("palavra_passe_atual")
def email_recuperacao(request):
    utilizador = request.user
    if utilizador.is_staff or utilizador.is_superuser:
        raise Http404
    formulario = EmailRecuperacaoForm(utilizador, request.POST if request.method == "POST" else None)
    if request.method == "POST" and formulario.is_valid():
        utilizador.email = formulario.cleaned_data["email"]
        utilizador.save(update_fields=["email"])
        messages.success(request, _("E-mail de recuperação guardado."))
        return redirect("loja:email_recuperacao")
    return render(request, "loja/email_recuperacao.html", {"form": formulario, "secao": "biblioteca"})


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
