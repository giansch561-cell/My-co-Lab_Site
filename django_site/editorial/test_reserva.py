from datetime import date, datetime, timedelta, timezone
from io import StringIO
import os
from tempfile import TemporaryDirectory
from unittest import skipUnless
from unittest.mock import patch

from django.core import mail
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase, override_settings

from .management.commands.verificar_reserva_editorial import contar_semanas
from .models import Artigo


@skipUnless(os.name == "posix", "O serviço de avisos corre no Raspberry Pi.")
@override_settings(
    EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
    MYCOLAB_AVISOS_EMAIL="editor@example.com",
    MYCOLAB_RESERVA_INICIO="2027-01-22",
)
class ReservaEditorialTest(TestCase):
    def setUp(self):
        pasta = TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        estado = patch.dict(os.environ, {"STATE_DIRECTORY": pasta.name})
        estado.start()
        self.addCleanup(estado.stop)

    def verificar(self, momento, **opcoes):
        saida = StringIO()
        with patch("django.utils.timezone.now", return_value=momento):
            call_command("verificar_reserva_editorial", stdout=saida, **opcoes)
        return saida.getvalue()

    def test_envia_o_defice_por_semana_mesmo_com_mais_de_doze_artigos(self):
        inicio = datetime(2027, 1, 22, 8, tzinfo=timezone.utc)
        for semana, quantidade in enumerate((5, 2, 3, 3)):
            for numero in range(quantidade):
                Artigo.objects.create(
                    titulo=f"Artigo {semana}.{numero}",
                    titulo_de="Der Artikel",
                    titulo_en="The article",
                    slug=f"artigo-{semana}-{numero}",
                    agendado_para=inicio + timedelta(weeks=semana, days=numero),
                )
        Artigo.objects.create(
            titulo="Rascunho",
            slug="rascunho",
            publicado_em=inicio + timedelta(weeks=1),
        )
        agora = inicio - timedelta(days=2)
        self.assertIn("29/01/2027 a 04/02/2027 — 2 de 3 artigos. Falta 1.", self.verificar(agora, prever=True))
        self.assertEqual(len(mail.outbox), 0)

        self.verificar(agora)
        self.verificar(agora + timedelta(days=1))
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ["editor@example.com"])
        self.assertIn("29/01/2027 a 04/02/2027 — 2 de 3 artigos. Falta 1.", mail.outbox[0].body)
        self.assertNotIn("22/01/2027", mail.outbox[0].body)

        artigo = Artigo.objects.get(slug="artigo-1-0")
        artigo.agendado_para = None
        artigo.save(update_fields=["agendado_para"])
        self.verificar(agora + timedelta(days=1))
        self.assertEqual(len(mail.outbox), 2)
        self.assertIn("29/01/2027 a 04/02/2027 — 1 de 3 artigos. Faltam 2.", mail.outbox[-1].body)

    def test_conta_as_publicacoes_manuais_da_semana_com_limites_suicos(self):
        Artigo.objects.create(
            titulo="Sexta-feira na Suíça",
            slug="publicado",
            publicado=True,
            publicado_em=datetime(2027, 4, 1, 22, tzinfo=timezone.utc),
        )
        Artigo.objects.create(
            titulo="Ainda quinta-feira na Suíça",
            slug="semana-anterior",
            agendado_para=datetime(2027, 4, 1, 21, 59, tzinfo=timezone.utc),
        )
        agora = datetime(2027, 4, 4, 8, tzinfo=timezone.utc)
        semanas = contar_semanas(agora, date(2027, 1, 22))
        self.assertEqual(semanas, {date(2027, 4, 2 + (n * 7)): int(n == 0) for n in range(4)})

    def test_repete_apos_sete_dias_e_tenta_de_novo_se_o_primeiro_envio_falhar(self):
        agora = datetime(2026, 12, 1, 8, tzinfo=timezone.utc)
        comanda = "editorial.management.commands.verificar_reserva_editorial.send_mail"
        with patch(comanda, side_effect=OSError("SMTP indisponível")):
            with self.assertRaises(CommandError):
                self.verificar(agora)
        self.verificar(agora + timedelta(days=1))
        self.verificar(agora + timedelta(days=7))
        self.assertEqual(len(mail.outbox), 1)
        self.verificar(agora + timedelta(days=8))
        self.assertEqual(len(mail.outbox), 2)
