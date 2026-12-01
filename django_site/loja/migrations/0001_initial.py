from decimal import Decimal
import django.core.validators
import django.db.models.deletion
import loja.models
import uuid
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name='Produto',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('slug', models.SlugField(unique=True)),
                ('titulo', models.CharField(max_length=160)),
                ('titulo_de', models.CharField(blank=True, max_length=160)),
                ('titulo_en', models.CharField(blank=True, max_length=160)),
                ('resumo', models.TextField(blank=True)),
                ('resumo_de', models.TextField(blank=True)),
                ('resumo_en', models.TextField(blank=True)),
                ('preco', models.DecimalField(decimal_places=2, max_digits=8, validators=[django.core.validators.MinValueValidator(Decimal('0.01'))])),
                ('pdf', models.FileField(storage=loja.models.PrivatePDFStorage, upload_to='', validators=[django.core.validators.FileExtensionValidator(['pdf'])])),
                ('ativo', models.BooleanField(default=False)),
            ],
        ),
        migrations.CreateModel(
            name='Compra',
            fields=[
                ('id', models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ('valor', models.DecimalField(decimal_places=2, max_digits=8)),
                ('pedido_paypal', models.CharField(blank=True, max_length=64, null=True, unique=True)),
                ('aprovacao_paypal', models.URLField(blank=True, max_length=512)),
                ('captura_paypal', models.CharField(blank=True, max_length=64, null=True, unique=True)),
                ('pago_em', models.DateTimeField(blank=True, null=True)),
                ('cliente', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to=settings.AUTH_USER_MODEL)),
                ('produto', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to='loja.produto')),
            ],
            options={
                'constraints': [models.UniqueConstraint(fields=('cliente', 'produto'), name='loja_uma_compra_por_produto')],
            },
        ),
    ]
