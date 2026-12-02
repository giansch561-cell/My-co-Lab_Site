# My-co-Lab em Django

Estrutura da primeira versão em português. Funciona como aplicação independente.
Os artigos, as fichas, os métodos de cultivo, os textos das páginas e a
bibliografia são editáveis na administração de Django.

## Abrir a versão local

Na pasta que contém `manage.py`, com Python 3.10 ou superior:

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Abre `http://127.0.0.1:8000/` para ver o site e
`http://127.0.0.1:8000/admin/` para entrar na administração.

## Preencher depois

- **Páginas.** Escolhe a secção para acrescentar os seus textos e a imagem. Nas
  secções À volta dos cogumelos, Cultivo e Cogumelos, a imagem é usada no
  respetivo cartão do Início. A secção **MycoBox** fornece a imagem para o seu
  cartão do Início e apresenta o timelapse.
- **À volta dos cogumelos e Cogumelos.** A introdução e a imagem de cada secção
  também personalizam a abertura do respetivo catálogo. Sem esses dados, a abertura usa os
  textos e a imagem incluídos no site.
- **Artigos, Cogumelos, Métodos de cultivo e Guias GrowBox.** Cria as fichas como rascunho.
  Marca **Publicado** quando estiverem prontas. Nos cogumelos, o esboço aparece
  no catálogo e a imagem na ficha individual. Consulta a
  [referência visual das fichas](../docs/planning/design_language.md#ilustrações-das-fichas-de-cogumelos).
- **Cultivo e GrowBox.** Acrescenta o preço e a ligação de compra quando o PDF estiver
  disponível. A ligação é apresentada quando ambos estiverem preenchidos.
- **Fontes.** Acrescenta as referências usadas. Aparecem na Bibliografia.
- **O que há de novo.** O Início mostra as três publicações mais recentes. A
  data é preenchida na primeira publicação. Para uma ficha já publicada
  antes desta atualização, indica a data original no campo **Data de publicação**.

## Agendar artigos

Em **Administração → Artigos**, guarda o título, o resumo e o texto nos três
idiomas. Preenche **Agendar publicação** com a data e a hora da Suíça e guarda
o artigo. A coluna **Estado** mostra se está em rascunho, agendado ou publicado.

À hora marcada, o artigo fica disponível no catálogo, na página individual e
em **O que há de novo**. Para publicar já, deixa o agendamento vazio e marca
**Publicado**. Para voltar a rascunho, limpa a data agendada e desmarca **Publicado**.

## Avisos por e-mail da reserva editorial

O Raspberry Pi verifica a reserva todos os dias às 09h00, hora da Suíça. Conta
os artigos publicados e agendados de cada uma das quatro semanas. O e-mail
indica quantos faltam para três em cada semana. Envia novo aviso quando surge
ou aumenta uma falta e repete ao fim de sete dias se ainda houver faltas.

Confere a contagem em **`myco-site`** com este comando.

```bash
.venv/bin/python manage.py verificar_reserva_editorial --prever
```

Para o Gmail, cria uma palavra-passe de aplicação com a verificação em dois
passos ativa. [Instruções do Google](https://support.google.com/accounts/answer/185833).
No bloco abaixo, escreve o endereço do Gmail em `MYCOLAB_AVISOS_EMAIL`. Esse
endereço serve de remetente e destinatário. Introduz a palavra-passe de aplicação
quando o terminal a pedir. O systemd lê essa credencial de um ficheiro protegido
no Raspberry Pi.

```bash
(
set -euo pipefail
cd ~/myco-lab-site-django/django_site
git pull --ff-only
.venv/bin/python manage.py migrate --noinput
sudo -v
sudo install -d -m 700 /etc/mycolab
sudo tee /etc/mycolab/reserva-editorial.env >/dev/null <<'EOF'
MYCOLAB_AVISOS_EMAIL=teu-endereco@gmail.com
MYCOLAB_SMTP_HOST=smtp.gmail.com
MYCOLAB_SMTP_PORT=587
MYCOLAB_SMTP_TLS=1
EOF
IFS= read -r -s -p 'Palavra-passe de aplicação do Gmail: ' mycolab_app_pass
printf '\n'
mycolab_app_pass=${mycolab_app_pass//[[:space:]]/}
if [ "${#mycolab_app_pass}" -ne 16 ]; then
    printf '%s\n' 'A palavra-passe de aplicação deve ter 16 caracteres.' >&2
    exit 1
fi
printf '%s\n' "$mycolab_app_pass" | sudo install -m 600 /dev/stdin /etc/mycolab/reserva-smtp-password
unset mycolab_app_pass
sudo install -m 644 deploy/mycolab-reserva-editorial.{service,timer} /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl start mycolab-reserva-editorial.service
sudo systemctl enable --now mycolab-reserva-editorial.timer
sudo systemctl list-timers mycolab-reserva-editorial.timer
)
```

O arranque manual faz a primeira verificação. Se alguma semana estiver abaixo
de três artigos, confirma a chegada do aviso ao Gmail. Para ver o resultado do
envio, usa `sudo journalctl -u mycolab-reserva-editorial.service -n 20`.

Para usar TLS desde o início da ligação, configura `MYCOLAB_SMTP_PORT=465`,
`MYCOLAB_SMTP_TLS=0` e `MYCOLAB_SMTP_SSL=1` em `/etc/mycolab/reserva-editorial.env`.
Para usar STARTTLS, configura `MYCOLAB_SMTP_PORT=587`, `MYCOLAB_SMTP_TLS=1` e
`MYCOLAB_SMTP_SSL=0`. O serviço carrega esses valores no próximo arranque.

A primeira semana começa a 22 de janeiro de 2027. Se o calendário editorial
mudar, atualiza `MYCOLAB_RESERVA_INICIO` no ficheiro de configuração do serviço.

## Loja de demonstração no Raspberry Pi

No terminal ligado a `reddevil@myco-site`, abre `django_site` e executa:

```bash
bash deploy/preparar-loja-sandbox.sh
```

O comando instala as migrações, cria um produto de **2 CHF de teste** e pede o
Client ID e o Secret da aplicação PayPal **Sandbox**. Guarda as credenciais fora
do Git, configura o serviço `mycolab-preview.service` e liga a loja nesse serviço.

1. Abre **Loja** e cria uma conta de cliente Django. Escolhe o produto de teste.
2. No PayPal, entra com a conta fictícia **Personal** do Sandbox e aprova o pedido.
3. De regresso ao site, confirma o pagamento de teste. Em **A minha biblioteca**,
   verifica a data e descarrega o PDF de demonstração.
4. Termina sessão e volta a entrar para descarregar o PDF novamente.

O ficheiro de teste fica na pasta privada `django_site/pdfs-loja/`. As credenciais
deste percurso destinam-se ao Sandbox.

### Recuperação da palavra-passe da loja

O registo pede um e-mail de recuperação. Clientes com uma conta anterior podem
guardar um endereço em **A minha biblioteca → E-mail de recuperação** e
confirmá-lo com a palavra-passe atual.

Em **Iniciar sessão**, a ligação de recuperação usa o serviço de e-mail
configurado no Django. Para usar o Gmail do projeto no Raspberry Pi, cria uma
palavra-passe de aplicação com a verificação em dois passos ativa. No terminal
ligado a `reddevil@myco-site`, a partir de `django_site`, executa:

```bash
bash deploy/configurar-email-loja.sh contact.mycolab@gmail.com
```

O comando testa a autenticação SMTP antes de instalar a credencial do serviço
`mycolab-preview.service`. Para confirmar a entrega, pede uma ligação para
o endereço da conta de teste e abre-a numa janela com acesso ao endereço do site.

## Idiomas

Nos textos informativos, usa-se a terceira pessoa do singular, com formulações
impessoais como «descobre-se» ou «encontra-se». As traduções seguem o mesmo tom.

O seletor **PT · DE · EN** no cabeçalho abre a mesma página na língua escolhida.
O português mantém os endereços originais. As versões alemã e inglesa usam os
prefixos `/de/` e `/en/`.

No painel de administração, as páginas, os artigos, as fichas de cogumelos e os
métodos de cultivo têm secções **Alemão** e **Inglês**. Os campos por preencher
mostram o texto em português. As traduções do menu e dos botões já vêm com o site.
Depois de editar os ficheiros `.po` da interface, recompila-os com
`python manage.py compilemessages -l de -l en`, com GNU gettext instalado.

## MycoBox

A página **Timelapses** apresenta o vídeo da primeira colheita, quando já
carregado em **Páginas → MycoBox**, e os vídeos acrescentados em **Timelapses**.
Para uma experiência em vários idiomas, carrega o vídeo em português no campo
principal e as traduções nas secções **Alemão** e **Inglês** da mesma ficha.
Quando há uma versão no idioma selecionado, apresenta-se essa versão. As fichas
com um só vídeo apresentam o original em todos os idiomas.

A página **Live** consulta as medições a cada minuto. O contador parte da hora
real da última captura e usa um intervalo de 10 minutos entre fotografias.
Se o temporizador da câmara tiver outra cadência, define
`MYCOLAB_PHOTO_INTERVAL_SECONDS` no ambiente do serviço. Ao chegar à hora
prevista, a página verifica a chegada da fotografia a cada cinco segundos e
reinicia a contagem depois de carregar a nova imagem. Apresenta a hora de
captura e a hora da leitura em separado e gráficos das últimas 24 horas com
médias de 5 minutos.
No Raspberry Pi, reutiliza a fotografia que a Montra Digital recebe em
`~/.local/share/mycolab-growbox/latest.jpg` e lê a tabela
`projects_growboxreading` de `~/montra-digital/db.sqlite3` em modo só de leitura.
Para caminhos diferentes, define `MYCOLAB_LIVE_PHOTO` e
`MYCOLAB_LIVE_READINGS` no ambiente do serviço.

No `myco-site`, os ficheiros `deploy/mycolab-live-photo.path` e
`deploy/mycolab-live-photo.service` guardam as horas das últimas duas fotografias.
Depois de instalar os dois em `/etc/systemd/system/`, recarrega o systemd e ativa
`mycolab-live-photo.path`. Executa `mycolab-live-photo.service` uma vez para
registar a fotografia que já lá estiver.

Para calcular os tempos de ventilação e humidificação, o painel usa o estado
registado até à medição seguinte. Intervalos de mais de dois minutos entre
medições ficam fora da estimativa e são assinalados como registo parcial.
As leituras exteriores aparecem quando a base de dados que recebe as medições
inclui `external_temperature_c` e `external_humidity_percent`.

O servidor `runserver` serve a prévia local. A publicação tem configuração
própria. Se desativares a prévia com `DJANGO_DEBUG=0`, define
`DJANGO_SECRET_KEY` e `DJANGO_ALLOWED_HOSTS` no ambiente.
