from django.contrib import admin
from django.db.models.functions import Coalesce, Now
from django.utils import timezone

from .models import Artigo, Cogumelo, EtapaArtigo, Fonte, GuiaGrowBox, MetodoCultivo, Pagina, Timelapse


class AdminComTraducoes(admin.ModelAdmin):
    def get_fieldsets(self, request, obj=None):
        campos = self.get_fields(request, obj)
        return (
            ("Português e definições comuns", {
                "fields": [campo for campo in campos if not campo.endswith(("_de", "_en"))],
            }),
            ("Alemão", {
                "fields": [campo for campo in campos if campo.endswith("_de")],
                "classes": ("collapse",),
            }),
            ("Inglês", {
                "fields": [campo for campo in campos if campo.endswith("_en")],
                "classes": ("collapse",),
            }),
        )


@admin.register(Pagina)
class PaginaAdmin(AdminComTraducoes):
    list_display = ("secao",)


class FichaAdmin(AdminComTraducoes):
    list_display = ("titulo", "publicado", "publicado_em", "ordem")
    list_filter = ("publicado",)
    search_fields = ("titulo", "titulo_de", "titulo_en")
    prepopulated_fields = {"slug": ("titulo",)}


class EtapaArtigoInline(admin.StackedInline):
    model = EtapaArtigo
    extra = 0
    fields = ("dia", "data", "imagem", "legenda", "legenda_de", "legenda_en")


class EstadoArtigoFilter(admin.SimpleListFilter):
    title = "estado"
    parameter_name = "estado"

    def lookups(self, request, model_admin):
        return (("rascunho", "Rascunho"), ("agendado", "Agendado"), ("publicado", "Publicado"))

    def queryset(self, request, queryset):
        if self.value() == "rascunho":
            return queryset.filter(agendado_para__isnull=True, publicado=False)
        if self.value() == "agendado":
            return queryset.filter(agendado_para__gt=Now())
        if self.value() == "publicado":
            return queryset.visiveis()
        return queryset


@admin.register(Artigo)
class ArtigoAdmin(FichaAdmin):
    inlines = (EtapaArtigoInline,)
    list_display = ("titulo", "estado_publicacao", "data_publicacao", "ordem")
    list_filter = (EstadoArtigoFilter,)

    @admin.display(description="Estado")
    def estado_publicacao(self, artigo):
        if artigo.agendado_para is not None:
            return "Agendado" if artigo.agendado_para > timezone.now() else "Publicado"
        return "Publicado" if artigo.publicado else "Rascunho"

    @admin.display(description="Data de publicação", ordering=Coalesce("agendado_para", "publicado_em"))
    def data_publicacao(self, artigo):
        return artigo.agendado_para or artigo.publicado_em


admin.site.register([Cogumelo, MetodoCultivo, GuiaGrowBox], FichaAdmin)
admin.site.register(Fonte)
admin.site.register(Timelapse, AdminComTraducoes)
