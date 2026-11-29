from django.contrib import admin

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


@admin.register(Artigo)
class ArtigoAdmin(FichaAdmin):
    inlines = (EtapaArtigoInline,)


admin.site.register([Cogumelo, MetodoCultivo, GuiaGrowBox], FichaAdmin)
admin.site.register(Fonte)
admin.site.register(Timelapse, AdminComTraducoes)
