#!/usr/bin/env bash
set -euo pipefail

cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."
sudo -v
.venv/bin/python manage.py migrate --noinput
.venv/bin/python manage.py preparar_loja_sandbox

IFS= read -r -s -p 'Client ID Sandbox: ' paypal_client_id </dev/tty
printf '\n'
IFS= read -r -s -p 'Secret Sandbox atual: ' paypal_sandbox_secret </dev/tty
printf '\n'
if [[ ! "$paypal_client_id" =~ ^[[:alnum:]_-]+$ || ! "$paypal_sandbox_secret" =~ ^[[:alnum:]_-]+$ ]]; then
    printf '%s\n' 'Copia as duas credenciais do Sandbox, sem espaços.' >&2
    exit 1
fi

sudo install -d -m 700 /etc/mycolab
printf 'MYCOLAB_LOJA_SANDBOX=1\nMYCOLAB_PAYPAL_CLIENT_ID=%s\n' "$paypal_client_id" |
    sudo install -m 600 /dev/stdin /etc/mycolab/loja-sandbox.env
printf '%s\n' "$paypal_sandbox_secret" |
    sudo install -m 600 /dev/stdin /etc/mycolab/paypal-sandbox-secret
unset paypal_sandbox_secret paypal_client_id

drop_in=/etc/systemd/system/mycolab-preview.service.d
sudo install -d -m 755 "$drop_in"
sudo tee "$drop_in/loja-sandbox.conf" >/dev/null <<'EOF'
[Service]
EnvironmentFile=/etc/mycolab/loja-sandbox.env
LoadCredential=paypal-sandbox-secret:/etc/mycolab/paypal-sandbox-secret
EOF
sudo systemctl daemon-reload
sudo systemctl restart mycolab-preview.service
sudo systemctl is-active mycolab-preview.service
