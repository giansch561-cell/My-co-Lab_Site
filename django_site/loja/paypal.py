import base64
import json
import logging
import re
from decimal import Decimal, InvalidOperation
from http.client import HTTPException, HTTPSConnection
from urllib.parse import urlsplit

from django.conf import settings

logger = logging.getLogger(__name__)
MOEDA = "CHF"
HOST = "api-m.sandbox.paypal.com"


class ErroPayPal(Exception):
    pass


def _enviar(metodo, caminho, corpo, cabecalhos):
    conn = HTTPSConnection(HOST, timeout=12)
    try:
        conn.request(metodo, caminho, corpo, cabecalhos)
        resposta = conn.getresponse()
        if resposta.status >= 300:
            logger.warning("PayPal Sandbox devolveu HTTP %s em %s", resposta.status, metodo)
            raise ErroPayPal
        dados = json.load(resposta)
        if not isinstance(dados, dict):
            raise ErroPayPal
        return dados
    except (OSError, HTTPException, ValueError) as erro:
        raise ErroPayPal from erro
    finally:
        conn.close()


def _token():
    cliente = settings.MYCOLAB_PAYPAL_CLIENT_ID
    segredo = settings.MYCOLAB_PAYPAL_SECRET
    if not cliente or not segredo:
        raise ErroPayPal
    auth = base64.b64encode(f"{cliente}:{segredo}".encode()).decode()
    dados = _enviar("POST", "/v1/oauth2/token", "grant_type=client_credentials", {
        "Authorization": f"Basic {auth}",
        "Content-Type": "application/x-www-form-urlencoded",
    })
    if not (token := dados.get("access_token")):
        raise ErroPayPal
    return token


def _id_valido(valor):
    return isinstance(valor, str) and bool(re.fullmatch(r"[A-Za-z0-9-]{1,64}", valor))


def _pedido(metodo, caminho, token, corpo=None, request_id=None):
    headers = {"Authorization": f"Bearer {token}", "Prefer": "return=representation"}
    if corpo is not None:
        headers["Content-Type"] = "application/json"
    if request_id:
        headers["PayPal-Request-Id"] = request_id
    return _enviar(metodo, caminho, json.dumps(corpo) if corpo is not None else None, headers)


def criar_pedido(compra, retorno, cancelamento):
    dados = _pedido("POST", "/v2/checkout/orders", _token(), {
        "intent": "CAPTURE",
        "purchase_units": [{
            "reference_id": compra.pk.hex,
            "amount": {"currency_code": MOEDA, "value": f"{compra.valor:.2f}"},
        }],
        "payment_source": {"paypal": {"experience_context": {
            "shipping_preference": "NO_SHIPPING",
            "user_action": "CONTINUE",
            "return_url": retorno,
            "cancel_url": cancelamento,
        }}},
    }, request_id=f"{compra.pk.hex}-1")
    for link in dados.get("links", []):
        if link.get("rel") in {"payer-action", "approve"}:
            destino = link.get("href", "")
            url = urlsplit(destino)
            if (
                url.scheme == "https"
                and url.netloc == "www.sandbox.paypal.com"
                and len(destino) <= 512
                and _id_valido(dados.get("id"))
            ):
                return dados["id"], destino
    raise ErroPayPal


def confirmar_pagamento(compra):
    if not _id_valido(compra.pedido_paypal):
        raise ErroPayPal
    token = _token()
    caminho = f"/v2/checkout/orders/{compra.pedido_paypal}"
    dados = _pedido("GET", caminho, token)
    if dados.get("status") == "APPROVED":
        dados = _pedido("POST", f"{caminho}/capture", token, {}, request_id=f"{compra.pk.hex}-2")
    if dados.get("id") != compra.pedido_paypal or dados.get("status") != "COMPLETED":
        raise ErroPayPal
    return _captura_concluida(compra, dados)


def _captura_concluida(compra, dados):
    try:
        unidade, = dados["purchase_units"]
        captura, = unidade["payments"]["captures"]
        montante = captura["amount"]
        if (
            unidade.get("reference_id") == compra.pk.hex
            and captura.get("status") == "COMPLETED"
            and montante["currency_code"] == MOEDA
            and Decimal(montante["value"]) == compra.valor
            and _id_valido(captura.get("id"))
        ):
            return captura["id"]
    except (KeyError, TypeError, ValueError, InvalidOperation) as erro:
        raise ErroPayPal from erro
    raise ErroPayPal
