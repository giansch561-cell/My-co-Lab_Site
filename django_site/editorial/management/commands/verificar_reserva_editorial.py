from collections import Counter
from datetime import date, datetime, time, timedelta
import json
import os
from pathlib import Path

from django.conf import settings
from django.core.mail import send_mail
from django.core.management.base import BaseCommand, CommandError
from django.db.models import Q
from django.db.models.functions import Coalesce
from django.utils import timezone

from editorial.models import Artigo


MINIMO_SEMANAL = 3
SEMANAS_RESERVA = 4


def contar_semanas(agora, inicio_reserva):
    hoje = timezone.localdate(agora)
    semanas_passadas = max(0, (hoje - inicio_reserva).days // 7)
    inicio = inicio_reserva + timedelta(weeks=semanas_passadas)
    fim = inicio + timedelta(weeks=SEMANAS_RESERVA)
    datas = (
        Artigo.objects.annotate(data_editorial=Coalesce("agendado_para", "publicado_em"))
        .filter(
            Q(agendado_para__isnull=False) | Q(publicado=True, publicado_em__lte=agora),
            data_editorial__gte=timezone.make_aware(datetime.combine(inicio, time.min)),
            data_editorial__lt=timezone.make_aware(datetime.combine(fim, time.min)),
        )
        .values_list("data_editorial", flat=True)
    )
    contagens = Counter((timezone.localdate(data) - inicio).days // 7 for data in datas)
    return {inicio + timedelta(weeks=n): contagens[n] for n in range(SEMANAS_RESERVA)}


def linha_semana(inicio, quantidade):
    fim = inicio + timedelta(days=6)
    linha = f"{inicio:%d/%m/%Y} a {fim:%d/%m/%Y} — {quantidade} de {MINIMO_SEMANAL} artigos."
    falta = MINIMO_SEMANAL - quantidade
    if falta == 1:
        linha += " Falta 1."
    elif falta > 1:
        linha += f" Faltam {falta}."
    return linha


class Command(BaseCommand):
    help = "Verifica as quatro semanas da reserva editorial e envia um aviso por e-mail quando faltam artigos."

    def add_arguments(self, parser):
        parser.add_argument("--prever", action="store_true", help="Mostra a contagem sem enviar e-mail.")

    def handle(self, *args, **options):
        try:
            inicio_reserva = date.fromisoformat(settings.MYCOLAB_RESERVA_INICIO)
        except ValueError as erro:
            raise CommandError("MYCOLAB_RESERVA_INICIO deve ter o formato AAAA-MM-DD.") from erro

        if options["prever"]:
            self.verificar(inicio_reserva)
            return

        import fcntl

        pasta = Path(os.environ.get("STATE_DIRECTORY", Path.home() / ".local/state/mycolab-reserva"))
        pasta.mkdir(mode=0o700, parents=True, exist_ok=True)
        with (pasta / "envio.lock").open("a", encoding="utf-8") as bloqueio:
            fcntl.flock(bloqueio, fcntl.LOCK_EX)
            self.verificar(inicio_reserva, pasta / "aviso.json")

    def verificar(self, inicio_reserva, caminho=None):
        agora = timezone.now()
        semanas = contar_semanas(agora, inicio_reserva)
        for inicio, quantidade in semanas.items():
            self.stdout.write(linha_semana(inicio, quantidade))
        if caminho is not None:
            self.verificar_envio(caminho, semanas, timezone.localdate(agora))

    def verificar_envio(self, caminho, semanas, hoje):
        try:
            estado = json.loads(caminho.read_text(encoding="utf-8"))
        except FileNotFoundError:
            estado = {}

        faltas = {
            inicio.isoformat(): MINIMO_SEMANAL - quantidade
            for inicio, quantidade in semanas.items()
            if quantidade < MINIMO_SEMANAL
        }
        anteriores = estado.get("faltas", {})
        ultimo_envio = date.fromisoformat(estado.get("ultimo_envio", date.min.isoformat()))
        nova_falta = any(quantidade > anteriores.get(semana, 0) for semana, quantidade in faltas.items())
        if faltas and (nova_falta or (hoje - ultimo_envio).days >= 7):
            self.enviar(faltas)
            ultimo_envio = hoje

        novo_estado = {"faltas": faltas, "ultimo_envio": ultimo_envio.isoformat()}
        if novo_estado != estado:
            temporario = caminho.with_suffix(".tmp")
            temporario.write_text(json.dumps(novo_estado), encoding="utf-8")
            temporario.replace(caminho)

    def enviar(self, faltas):
        destinatario = settings.MYCOLAB_AVISOS_EMAIL
        if not destinatario:
            raise CommandError("Define MYCOLAB_AVISOS_EMAIL para receber o aviso da reserva editorial.")
        linhas = [linha_semana(date.fromisoformat(semana), MINIMO_SEMANAL - falta) for semana, falta in faltas.items()]
        mensagem = "Há semanas abaixo do mínimo de três artigos.\n\n" + "\n".join(linhas)
        mensagem += "\n\nAgenda os artigos em falta em Administração → Artigos do My-co-Lab."
        try:
            enviados = send_mail("My-co-Lab · Faltam artigos na reserva", mensagem, None, [destinatario])
        except OSError as erro:
            raise CommandError(f"O aviso não foi enviado: {erro}") from erro
        if enviados != 1:
            raise CommandError("O servidor de e-mail não confirmou o envio do aviso.")
        self.stdout.write("Aviso da reserva editorial enviado.")
