import uuid
from decimal import Decimal

from django.conf import settings
from django.core.files.storage import FileSystemStorage
from django.core.validators import FileExtensionValidator, MinValueValidator
from django.db import models
from django.utils.translation import get_language


class PrivatePDFStorage(FileSystemStorage):
    def __init__(self):
        super().__init__(file_permissions_mode=0o600, directory_permissions_mode=0o700)

    @property
    def location(self):
        return str(settings.MYCOLAB_LOJA_PDFS.resolve())

    def url(self, name):
        raise ValueError("Os PDFs da loja são servidos pela biblioteca.")


class Produto(models.Model):
    slug = models.SlugField(unique=True)
    titulo = models.CharField(max_length=160)
    titulo_de = models.CharField(max_length=160, blank=True)
    titulo_en = models.CharField(max_length=160, blank=True)
    resumo = models.TextField(blank=True)
    resumo_de = models.TextField(blank=True)
    resumo_en = models.TextField(blank=True)
    preco = models.DecimalField(max_digits=8, decimal_places=2, validators=[MinValueValidator(Decimal("0.01"))])
    pdf = models.FileField(storage=PrivatePDFStorage, validators=[FileExtensionValidator(["pdf"])])
    ativo = models.BooleanField(default=False)

    def __str__(self):
        return self.titulo

    def texto_localizado(self, campo):
        idioma = get_language()
        return getattr(self, f"{campo}_{idioma}", "") or getattr(self, campo)

    @property
    def titulo_localizado(self):
        return self.texto_localizado("titulo")

    @property
    def resumo_localizado(self):
        return self.texto_localizado("resumo")


class Compra(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    cliente = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    produto = models.ForeignKey(Produto, on_delete=models.PROTECT)
    valor = models.DecimalField(max_digits=8, decimal_places=2)
    pedido_paypal = models.CharField(max_length=64, unique=True, null=True, blank=True)
    aprovacao_paypal = models.URLField(max_length=512, blank=True)
    captura_paypal = models.CharField(max_length=64, unique=True, null=True, blank=True)
    pago_em = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["cliente", "produto"], name="loja_uma_compra_por_produto"),
        ]
