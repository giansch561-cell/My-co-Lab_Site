#!/usr/bin/env bash
set -euo pipefail

servidor=${1:?Indica o utilizador e o endereço SSH do Raspberry Pi do site.}
cd ~/My-co-Lab
original=media/timelapse/segunda-frutificacao-definitiva.mp4
destino=media/timelapse/segunda-frutificacao-site

# Os limites abaixo correspondem aos fotogramas deste vídeo já verificado.
if ! printf '%s  %s\n' b4ed87cd355c16a8dd1d111296562bd306c59c0b48f1909757a3b67c852ca8bc "$original" |
    sha256sum -c --status; then
    printf 'Não encontrei o vídeo definitivo verificado em %s.\n' "$original" >&2
    exit 1
fi

mkdir -p "$destino"
temporaria=$(mktemp -d "$destino/.render.XXXXXX")
trap 'rm -f -- "$temporaria"/{filtros.txt,titulo.txt,legenda.txt,video.mp4}; rmdir -- "$temporaria"' EXIT
fontes=/usr/share/fonts/truetype/dejavu
limites=(0 4 28 51 75 99 122 146 287 429 570 712 837)

renderizar() {
    local rotulo=$1 ficheiro=$2 titulo=$3 legenda=$4 dia
    if [[ -s "$destino/$ficheiro" ]]; then
        printf 'Vídeo já preparado %s\n' "$ficheiro"
        return
    fi

    printf 'A gerar %s\n' "$ficheiro"
    {
        printf "drawbox=x=14:y=14:w=151:h=44:color=0x0d0e0b:t=fill:enable='lt(n,837)'"
        for dia in {0..11}; do
            printf ",drawtext=fontfile=%s/DejaVuSans-Bold.ttf:text='%s %s':fontcolor=white:fontsize=27:x=22:y=22:enable='between(n,%s,%s)'" \
                "$fontes" "$rotulo" "$dia" "${limites[dia]}" "$((limites[dia + 1] - 1))"
        done
        if [[ "$rotulo" != DIA ]]; then
            printf '%s' "$titulo" > "$temporaria/titulo.txt"
            printf '%s' "$legenda" > "$temporaria/legenda.txt"
            printf ",drawbox=x=0:y=425:w=iw:h=115:color=0x141814:t=fill:enable='gte(n,837)'"
            printf ",drawtext=fontfile=%s/DejaVuSans.ttf:textfile=%s/titulo.txt:fontcolor=0xf7f1e4:fontsize=30:x=24:y=444:enable='gte(n,837)'" "$fontes" "$temporaria"
            printf ",drawtext=fontfile=%s/DejaVuSans.ttf:textfile=%s/legenda.txt:fontcolor=0xe1dbce:fontsize=21:x=24:y=490:enable='gte(n,837)'" "$fontes" "$temporaria"
        fi
    } > "$temporaria/filtros.txt"

    ffmpeg -nostdin -hide_banner -loglevel error -threads 2 -i "$original" \
        -filter_threads 2 -filter_script:v "$temporaria/filtros.txt" -map 0:v:0 \
        -map_metadata -1 -fps_mode passthrough -c:v libx264 -threads 3 \
        -preset fast -crf 18 -pix_fmt yuv420p -movflags +faststart "$temporaria/video.mp4"
    mv -- "$temporaria/video.mp4" "$destino/$ficheiro"
}

pt=Projeto1_Segunda_Frutificacao_PT.mp4
de=Projekt1_Zweite_Fruchtung_DE.mp4
en=Project1_Second_Fruiting_EN.mp4
renderizar DIA "$pt" 'Segunda colheita' '2 de dezembro de 2026 · 21h15 · 86 g em fresco'
renderizar TAG "$de" 'Zweite Ernte' '2. Dezember 2026 · 21:15 Uhr · 86 g Frischgewicht'
renderizar DAY "$en" 'Second harvest' '2 December 2026 · 21:15 · 86 g fresh weight'

printf 'A copiar os vídeos para %s\n' "$servidor"
ssh "$servidor" 'mkdir -p ~/segunda-frutificacao-site'
scp "$destino/$pt" "$destino/$de" "$destino/$en" "$servidor:segunda-frutificacao-site/"

ssh "$servidor" 'cd ~/myco-lab-site-django/django_site && .venv/bin/python manage.py shell' <<'PY'
from datetime import date
from hashlib import file_digest
from pathlib import Path

from django.core.files import File
from django.core.management.base import CommandError
from django.db import transaction

from editorial.models import Timelapse


pasta = Path.home() / "segunda-frutificacao-site"
titulo = "Projeto 1 · Pleurotus ostreatus · Segunda frutificação"
videos = {
    "video": pasta / "Projeto1_Segunda_Frutificacao_PT.mp4",
    "video_de": pasta / "Projekt1_Zweite_Fruchtung_DE.mp4",
    "video_en": pasta / "Project1_Second_Fruiting_EN.mp4",
}

for caminho in videos.values():
    if not caminho.is_file() or not caminho.stat().st_size:
        raise CommandError(f"Falta o vídeo {caminho}")

novos_ficheiros = []
try:
    with transaction.atomic():
        try:
            ficha = Timelapse.objects.get(titulo=titulo)
        except Timelapse.DoesNotExist:
            ficha = Timelapse(titulo=titulo)
        except Timelapse.MultipleObjectsReturned as erro:
            raise CommandError(f"Há várias fichas com o título {titulo}.") from erro

        ficha.titulo_de = "Projekt 1 · Pleurotus ostreatus · Zweite Fruchtung"
        ficha.titulo_en = "Project 1 · Pleurotus ostreatus · Second fruiting"
        ficha.data = date(2026, 12, 2)
        for campo, caminho in videos.items():
            ficheiro = getattr(ficha, campo)
            with caminho.open("rb") as original:
                digest = file_digest(original, "sha256").digest()
                original.seek(0)
                if ficheiro and ficheiro.storage.exists(ficheiro.name):
                    with ficheiro.open("rb") as anterior:
                        if digest == file_digest(anterior, "sha256").digest():
                            continue
                ficheiro.save(caminho.name, File(original), save=False)
                novos_ficheiros.append((ficheiro.storage, ficheiro.name))
        ficha.save()
except Exception:
    for storage, nome in novos_ficheiros:
        storage.delete(nome)
    raise

print(f"Timelapse {ficha.pk} guardado em PT, DE e EN.")
PY
