#!/usr/bin/env bash
set -euo pipefail

remetente=${1:-}
if [[ ! "$remetente" =~ ^[[:alnum:].+_-]+@gmail\.com$ ]]; then
    printf '%s\n' 'Indica o endereço Gmail do projeto como argumento.' >&2
    exit 1
fi

cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."
IFS= read -r -s -p 'Palavra-passe de aplicação do Gmail: ' mycolab_loja_app_pass </dev/tty
printf '\n'
mycolab_loja_app_pass=${mycolab_loja_app_pass//[[:space:]]/}
if [[ ! "$mycolab_loja_app_pass" =~ ^[[:alnum:]]{16}$ ]]; then
    printf '%s\n' 'A palavra-passe de aplicação deve ter 16 caracteres, sem espaços.' >&2
    exit 1
fi

printf '%s' "$mycolab_loja_app_pass" | .venv/bin/python -c '
import smtplib
import ssl
import sys

try:
    with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=15, context=ssl.create_default_context()) as smtp:
        smtp.login(sys.argv[1], sys.stdin.read())
except smtplib.SMTPAuthenticationError as erro:
    raise SystemExit(f"O Gmail rejeitou a autenticação SMTP (código {erro.smtp_code}).")
except (OSError, smtplib.SMTPException) as erro:
    raise SystemExit(f"A ligação ao Gmail falhou ({type(erro).__name__}).")
print("Autenticação SMTP aceite pelo Gmail.")
' "$remetente"

sudo -v
sudo install -d -m 700 /etc/mycolab
printf '%s\n' "$mycolab_loja_app_pass" |
    sudo install -m 600 /dev/stdin /etc/mycolab/loja-smtp-password
unset mycolab_loja_app_pass

printf '%s\n' "MYCOLAB_AVISOS_EMAIL=$remetente" \
    MYCOLAB_SMTP_HOST=smtp.gmail.com \
    MYCOLAB_SMTP_PORT=465 \
    MYCOLAB_SMTP_TLS=0 \
    MYCOLAB_SMTP_SSL=1 |
    sudo install -m 600 /dev/stdin /etc/mycolab/loja-email.env

drop_in=/etc/systemd/system/mycolab-preview.service.d
sudo install -d -m 755 "$drop_in"
sudo tee "$drop_in/loja-email.conf" >/dev/null <<'EOF'
[Service]
EnvironmentFile=/etc/mycolab/loja-email.env
LoadCredential=smtp-password:/etc/mycolab/loja-smtp-password
EOF

sudo systemctl daemon-reload
sudo systemctl restart mycolab-preview.service
sudo systemctl is-active mycolab-preview.service
