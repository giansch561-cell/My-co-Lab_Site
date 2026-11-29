from django.conf import settings
from django.db.models import F
from django.db.models.functions import Coalesce
from django.http import FileResponse, Http404, JsonResponse
from django.shortcuts import render
from django.views.decorators.cache import cache_control, never_cache
from django.views.generic import DetailView, ListView

from .live import estado_live, ultima_fotografia
from .models import Artigo, Cogumelo, Fonte, GuiaGrowBox, MetodoCultivo, Pagina, Timelapse

IMAGEM_ABERTURA_ARTIGOS = "editorial/abertura-artigos.webp"
IMAGEM_ABERTURA_CULTIVO = "editorial/abertura-cultivo.webp"
IMAGEM_ABERTURA_COGUMELOS = "editorial/abertura-cogumelos.webp"
IMAGEM_ABERTURA_MYCOBOX = "editorial/abertura-growbox.webp"


def inicio(request):
    secoes = (
        (Pagina.Secao.ARTIGOS, "editorial:artigos", IMAGEM_ABERTURA_ARTIGOS),
        (Pagina.Secao.CULTIVO, "editorial:cultivo", IMAGEM_ABERTURA_CULTIVO),
        (Pagina.Secao.COGUMELOS, "editorial:cogumelos", IMAGEM_ABERTURA_COGUMELOS),
        (Pagina.Secao.MYCOBOX, "editorial:mycobox", IMAGEM_ABERTURA_MYCOBOX),
    )
    paginas = Pagina.objects.in_bulk(field_name="secao")
    cartoes = [
        {
            "titulo": secao.label,
            "rota": rota,
            "pagina": paginas.get(secao),
            "imagem_padrao": imagem_padrao,
        }
        for secao, rota, imagem_padrao in secoes
    ]
    publicacoes = [
        Artigo.objects.visiveis().annotate(data_novidade=Coalesce("agendado_para", "publicado_em")),
        *(
            modelo.objects.filter(publicado=True).annotate(data_novidade=F("publicado_em"))
            for modelo in (Cogumelo, MetodoCultivo, GuiaGrowBox)
        ),
    ]
    recentes = []
    for fichas in publicacoes:
        recentes.extend(fichas.filter(data_novidade__isnull=False).order_by("-data_novidade", "-pk")[:3])
    recentes.sort(key=lambda ficha: ficha.data_novidade, reverse=True)
    return render(
        request,
        "editorial/inicio.html",
        {
            "secao": "inicio",
            "pagina": paginas.get(Pagina.Secao.INICIO),
            "cartoes": cartoes,
            "recentes": recentes[:3],
        },
    )


def pagina(request, secao, titulo, imagem_padrao="", imagem_alt_padrao="", introducao_padrao=""):
    return render(
        request,
        "editorial/pagina.html",
        {
            "secao": secao,
            "titulo": titulo,
            "pagina": Pagina.objects.filter(secao=secao).first(),
            "imagem_padrao": imagem_padrao,
            "imagem_alt_padrao": imagem_alt_padrao,
            "introducao_padrao": introducao_padrao,
            "foto_live": ultima_fotografia() if secao == Pagina.Secao.MYCOBOX else None,
        },
    )


def bibliografia(request):
    return render(
        request,
        "editorial/bibliografia.html",
        {"fontes": Fonte.objects.all(), "secao": "bibliografia"},
    )


def timelapses(request):
    return render(
        request,
        "editorial/timelapses.html",
        {
            "secao": "mycobox",
            "pagina": Pagina.objects.filter(secao=Pagina.Secao.MYCOBOX).first(),
            "timelapses": Timelapse.objects.all(),
        },
    )


@never_cache
def live(request, parcial=False):
    modelo = "editorial/live_dados.html" if parcial else "editorial/live.html"
    return render(
        request,
        modelo,
        {"secao": "mycobox", **estado_live()},
    )


@cache_control(private=True, max_age=60)
def fotografia_live(request):
    try:
        foto = settings.MYCOLAB_LIVE_PHOTO.open("rb")
    except OSError as erro:
        raise Http404 from erro
    return FileResponse(foto, content_type="image/jpeg")


@never_cache
def estado_fotografia_live(request):
    foto = ultima_fotografia()
    return JsonResponse({"versao": foto["versao"] if foto else None})


class CatalogoView(ListView):
    template_name = "editorial/catalogo.html"
    context_object_name = "fichas"
    paginate_by = 18
    secao_pagina = None

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)
        if self.secao_pagina is not None:
            contexto["pagina"] = Pagina.objects.filter(secao=self.secao_pagina).first()
        return contexto


class FichaView(DetailView):
    template_name = "editorial/ficha.html"
    context_object_name = "ficha"


class ArtigoView(FichaView):
    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)
        contexto["etapas"] = self.object.etapas.all()
        return contexto
