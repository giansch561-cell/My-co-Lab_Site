from decimal import Decimal
from io import BytesIO

from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand, CommandError
from PIL import Image, ImageDraw, ImageFont

from loja.models import Produto


class Command(BaseCommand):
    help = "Cria o primeiro produto e o PDF de demonstração para compras de teste."

    def handle(self, *args, **options):
        produto, criado = Produto.objects.get_or_create(
            slug="cultivo-em-saco-sandbox",
            defaults={
                "titulo": "Cultivar cogumelos-ostra num saco pronto",
                "titulo_de": "Austernseitlinge im fertigen Zuchtbeutel anbauen",
                "titulo_en": "Growing oyster mushrooms in a ready-to-fruit bag",
                "resumo": "PDF de demonstração para testar a compra e o acesso pela biblioteca.",
                "resumo_de": "Demo-PDF zum Testen des Kaufs und des Zugriffs über die Bibliothek.",
                "resumo_en": "Demo PDF for testing checkout and access through the library.",
                "preco": Decimal("2.00"),
            },
        )
        if produto.pdf and produto.pdf.storage.exists(produto.pdf.name):
            if not produto.ativo:
                raise CommandError("O produto existe e foi desativado. Revê o estado na administração.")
            self.stdout.write("O produto de teste já está disponível.")
            return

        pagina = Image.new("RGB", (840, 1188), "#f8f3e8")
        desenho = ImageDraw.Draw(pagina)
        desenho.text((70, 105), "My-co-Lab", fill="#37472f", font=ImageFont.load_default(size=50))
        desenho.text((70, 205), "PDF de teste / Sandbox", fill="#413932", font=ImageFont.load_default(size=30))
        ficheiro = BytesIO()
        pagina.save(ficheiro, "PDF")
        produto.pdf.save("myco-lab-sandbox.pdf", ContentFile(ficheiro.getvalue()), save=False)
        produto.ativo = True
        produto.save(update_fields=["pdf", "ativo"])
        self.stdout.write(self.style.SUCCESS("Produto de teste disponível em /loja/."))
