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
mycolab_loja_app_pass=$(printf '%s' "$mycolab_loja_app_pass" | .venv/bin/python -c '
import re
import sys

entrada = sys.stdin.read()
senha = "".join(caractere for caractere in entrada
                if not caractere.isspace() and caractere not in "\u200b\ufeff")
if not re.fullmatch(r"[A-Za-z0-9]{16}", senha):
    print(f"Foram recebidos {len(senha)} caracteres após retirar os espaços.", file=sys.stderr)
    raise SystemExit("Copia apenas os quatro grupos do código gerado pelo Google.")
sys.stdout.write(senha)
')

printf '%s' "$mycolab_loja_app_pass" | .venv/bin/python -c '
import smtplib
import ssl
import sys

from loja.smtp import GmailSMTPSSL

etapa = "ligação TLS a smtp.gmail.com:465"
smtp = None
try:
    smtp = GmailSMTPSSL("smtp.gmail.com", 465, timeout=15, context=ssl.create_default_context())
    etapa = "autenticação SMTP"
    smtp.login(sys.argv[1], sys.stdin.read())
except smtplib.SMTPAuthenticationError as erro:
    raise SystemExit(f"O Gmail rejeitou a autenticação SMTP (código {erro.smtp_code}).")
except (OSError, smtplib.SMTPException) as erro:
    raise SystemExit(f"Falha em {etapa} ({type(erro).__name__}).")
finally:
    if smtp is not None:
        smtp.close()
print("Autenticação SMTP aceite pelo Gmail.")
' "$remetente"

sudo -v
sudo install -d -m 700 /etc/mycolab
printf '%s\n' "$mycolab_loja_app_pass" |
    sudo install -m 600 /dev/stdin /etc/mycolab/loja-smtp-password
unset mycolab_loja_app_pass

printf '%s\n' "MYCOLAB_AVISOS_EMAIL=$remetente" \
    MYCOLAB_EMAIL_BACKEND=loja.smtp.GmailEmailBackend \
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
