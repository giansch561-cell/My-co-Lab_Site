from django import forms
from django.contrib import admin
from django.db import models

from .models import Produto


@admin.register(Produto)
class ProdutoAdmin(admin.ModelAdmin):
    list_display = ("titulo", "preco", "ativo")
    prepopulated_fields = {"slug": ("titulo",)}
    formfield_overrides = {models.FileField: {"widget": forms.FileInput}}
