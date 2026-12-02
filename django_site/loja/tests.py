from base64 import b64encode
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import call, patch
from urllib.parse import urlsplit

from django.contrib.auth import get_user_model
from django.core import mail
from django.core.management import call_command
from django.test import SimpleTestCase, TestCase, override_settings
from django.urls import reverse
from django.utils import timezone
from django.utils.translation import override

from .models import Compra, Produto
from .smtp import GmailEmailBackend, GmailSMTPSSL


class GmailSMTPTests(SimpleTestCase):
    def test_auth_login_espera_desafios_do_servidor(self):
        smtp = GmailEmailBackend(host="smtp.gmail.com", use_ssl=True).connection_class()
        self.assertIsInstance(smtp, GmailSMTPSSL)
        smtp.esmtp_features["auth"] = "PLAIN LOGIN"
        passos = [
            (334, b"VXNlcm5hbWU6"),
            (334, b"UGFzc3dvcmQ6"),
            (235, b"Authentication successful"),
        ]
        with patch.object(smtp, "ehlo_or_helo_if_needed"), patch.object(smtp, "docmd", side_effect=passos) as enviar:
            codigo, _ = smtp.login("teste@example.com", "senha-ficticia")
        self.assertEqual(codigo, 235)
        self.assertEqual(enviar.call_args_list, [
            call("AUTH", "LOGIN"),
            call(b64encode(b"teste@example.com").decode()),
            call(b64encode(b"senha-ficticia").decode()),
        ])
        self.assertFalse(hasattr(smtp, "password"))


@override_settings(MYCOLAB_LOJA_SANDBOX=True, MYCOLAB_PAYPAL_CLIENT_ID="teste", MYCOLAB_PAYPAL_SECRET="teste")
class PagamentoSandboxTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user_model = get_user_model()
        cls.cliente = user_model.objects.create_user("comprador")
        cls.outro = user_model.objects.create_user("outra-conta")

    def setUp(self):
        pasta = self.enterContext(TemporaryDirectory())
        self.enterContext(self.settings(MYCOLAB_LOJA_PDFS=Path(pasta)))
        call_command("preparar_loja_sandbox", stdout=StringIO())
        self.produto = Produto.objects.get()
        self.client.force_login(self.cliente)

    def comprar(self, enviar):
        enviar.side_effect = [
            {"access_token": "token-teste"},
            {
                "id": "PEDIDO-1",
                "links": [{"rel": "payer-action", "href": "https://www.sandbox.paypal.com/checkoutnow?token=PEDIDO-1"}],
            },
        ]
        url = reverse("loja:comprar", args=[self.produto.slug])
        redirecao = self.client.post(url)
        self.assertEqual(redirecao.status_code, 302)
        self.assertEqual(redirecao.url, "https://www.sandbox.paypal.com/checkoutnow?token=PEDIDO-1")
        compra = Compra.objects.get()
        self.assertEqual(self.client.post(url).url, redirecao.url)
        self.assertEqual(enviar.call_count, 2)
        return compra

    @staticmethod
    def captura(compra, status="COMPLETED", valor="2.00"):
        return {
            "id": compra.pedido_paypal,
            "status": "COMPLETED",
            "purchase_units": [{
                "reference_id": compra.pk.hex,
                "payments": {"captures": [{
                    "id": "CAPTURA-1", "status": status,
                    "amount": {"currency_code": "CHF", "value": valor},
                }]},
            }],
        }

    @patch("loja.paypal._enviar")
    def test_so_liberta_pdf_ao_comprador_apos_captura_confirmada(self, enviar):
        compra = self.comprar(enviar)
        confirmar = reverse("loja:confirmar", args=[compra.pk])
        pdf = reverse("loja:descarregar", args=[compra.pk])
        biblioteca = reverse("loja:biblioteca")
        self.assertEqual(self.client.get(pdf).status_code, 404)
        self.assertEqual(self.client.get(confirmar + "?token=errado").status_code, 404)
        self.assertContains(self.client.get(confirmar + "?token=PEDIDO-1"), "Confirmar pagamento de teste")
        self.assertEqual(enviar.call_count, 2)

        enviar.side_effect = [
            {"access_token": "token-teste"},
            {"id": "PEDIDO-1", "status": "APPROVED"},
            self.captura(compra),
        ]
        self.assertRedirects(self.client.post(confirmar), biblioteca)
        self.assertRedirects(self.client.post(confirmar), biblioteca)
        self.assertEqual(enviar.call_count, 5)
        self.assertEqual(enviar.call_args.args[:2], ("POST", "/v2/checkout/orders/PEDIDO-1/capture"))
        compra.refresh_from_db()
        self.assertEqual(compra.captura_paypal, "CAPTURA-1")

        self.client.logout()
        self.assertEqual(self.client.get(pdf).status_code, 302)
        self.client.force_login(self.cliente)
        self.assertContains(self.client.get(biblioteca), "Descarregar PDF")
        resposta = self.client.get(pdf)
        self.assertEqual(resposta["Content-Type"], "application/pdf")
        self.assertTrue(b"".join(resposta.streaming_content).startswith(b"%PDF-"))

        self.client.force_login(self.outro)
        self.assertEqual(self.client.post(confirmar).status_code, 404)
        self.assertEqual(self.client.get(pdf).status_code, 404)

    @patch("loja.paypal._enviar")
    def test_saldo_pendente_ou_montante_divergente_mantem_pdf_privado(self, enviar):
        compra = self.comprar(enviar)
        confirmar = reverse("loja:confirmar", args=[compra.pk])
        pdf = reverse("loja:descarregar", args=[compra.pk])
        for resposta in (self.captura(compra, status="PENDING"), self.captura(compra, valor="1.00")):
            enviar.side_effect = [{"access_token": "token-teste"}, resposta]
            self.assertEqual(self.client.post(confirmar).status_code, 502)
            self.assertEqual(self.client.get(pdf).status_code, 404)
        compra.refresh_from_db()
        self.assertIsNone(compra.pago_em)

    def test_catalogo_nos_tres_idiomas_e_oculto_quando_desligado(self):
        for caminho, titulo in (
            ("/loja/", self.produto.titulo),
            ("/de/loja/", self.produto.titulo_de),
            ("/en/loja/", self.produto.titulo_en),
        ):
            self.assertContains(self.client.get(caminho), titulo)
        self.assertContains(self.client.get("/de/loja/"), "Simulierte Zahlungen")
        self.assertContains(self.client.get("/en/loja/"), "My account")
        with self.settings(MYCOLAB_LOJA_SANDBOX=False):
            self.assertEqual(self.client.get("/loja/").status_code, 404)
            self.assertNotContains(self.client.get("/"), "/loja/")

    def test_criar_conta_terminar_sessao_e_voltar_a_biblioteca(self):
        self.client.logout()
        senha = "A7-planta-floresta!92"
        cadastro = self.client.post(reverse("loja:registar"), {
            "username": "cliente-novo", "email": "cliente@example.com",
            "password1": senha, "password2": senha,
        })
        self.assertRedirects(cadastro, reverse("loja:catalogo"))
        self.assertEqual(get_user_model().objects.get(username="cliente-novo").email, "cliente@example.com")
        self.assertContains(self.client.get("/conta/"), "Ainda não há compras nesta biblioteca.")
        self.assertRedirects(self.client.post(reverse("loja:sair")), reverse("loja:catalogo"))
        self.assertEqual(self.client.get("/conta/").status_code, 302)
        autenticar = self.client.post(reverse("loja:entrar"), {
            "username": "cliente-novo", "password": senha,
        })
        self.assertRedirects(autenticar, reverse("loja:biblioteca"))
        with override("pt-pt"):
            for caminho, indicacao in (
                ("/conta/", "Sessão iniciada como cliente-novo"),
                ("/de/conta/", "Angemeldet als cliente-novo"),
                ("/en/conta/", "Signed in as cliente-novo"),
            ):
                self.assertContains(self.client.get(caminho), indicacao)

    def test_recuperar_conta_antiga_preserva_compra_e_invalida_ligacao(self):
        senha_antiga = "Y2!bosque-musgo-86"
        senha_nova = "Algo-diferente!72"
        self.cliente.set_password(senha_antiga)
        self.cliente.save(update_fields=["password"])
        self.client.force_login(self.cliente)
        Compra.objects.create(
            cliente=self.cliente, produto=self.produto, valor=self.produto.preco,
            captura_paypal="EXEMPLO-PAGO", pago_em=timezone.now(),
        )
        email_url = reverse("loja:email_recuperacao")
        email = "comprador@example.com"
        self.assertContains(self.client.post(email_url, {
            "email": email, "palavra_passe_atual": "incorreta",
        }), "A palavra-passe atual está incorreta.")
        self.cliente.refresh_from_db()
        self.assertEqual(self.cliente.email, "")
        self.assertRedirects(self.client.post(email_url, {
            "email": email, "palavra_passe_atual": senha_antiga,
        }), email_url)
        self.client.logout()

        with override("pt-pt"):
            resposta = self.client.post("/de/conta/recuperar/", {"email": email}, secure=True)
            self.assertRedirects(resposta, "/de/conta/recuperar/enviado/", fetch_redirect_response=False)
            mensagem, = mail.outbox
            self.assertEqual(mensagem.to, [email])
            self.assertEqual(mensagem.subject, "Passwort für My-co-Lab zurücksetzen")
            self.assertIn(self.cliente.username, mensagem.body)
            url = next(linha for linha in mensagem.body.splitlines() if linha.startswith("https://testserver/"))
            caminho = urlsplit(url).path
            self.assertTrue(caminho.startswith("/de/conta/recuperar/"))
            redirecao = self.client.get(caminho, secure=True)
            self.assertEqual(redirecao.status_code, 302)
            self.assertContains(self.client.get(redirecao.url, secure=True), "Neues Passwort wählen")
            resposta = self.client.post(redirecao.url, {
                "new_password1": senha_nova, "new_password2": senha_nova,
            }, secure=True)
            self.assertRedirects(resposta, "/de/conta/recuperar/concluido/", fetch_redirect_response=False)
            self.assertContains(self.client.get(caminho, secure=True), "Der Link ist abgelaufen")
            self.assertFalse(self.client.login(username=self.cliente.username, password=senha_antiga))
            self.assertTrue(self.client.login(username=self.cliente.username, password=senha_nova))
            self.assertContains(self.client.get("/conta/"), "Descarregar PDF")

    def test_recuperacao_ignora_administradores_e_enderecos_desconhecidos(self):
        get_user_model().objects.create_superuser("admin-loja", "admin@example.com", "A7-teste-musgo!85")
        self.client.logout()
        with override("pt-pt"):
            for email in ("admin@example.com", "desconhecido@example.com"):
                resposta = self.client.post("/en/conta/recuperar/", {"email": email})
                self.assertRedirects(resposta, "/en/conta/recuperar/enviado/")
            self.assertEqual(len(mail.outbox), 0)
