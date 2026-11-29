from django.db import migrations


LIVROS = (
    ("Die wundersame Welt der Pilze", "Helen L. Pursey · Albatros Verlag AG · 1977"),
    (
        "Pilze selbst anbauen",
        "In Haus und Garten · Nicola Krämer / Jolanda Englbrecht · Ulmer · 2021 · ISBN 978-3-8001-0393-5",
    ),
    (
        "Speisepilze selbst anbauen",
        "Für drinnen und draußen · Stefanie Goldscheider · BLV · ISBN 978-3-8354-1805-9",
    ),
    ("Cogumelos do Norte de Portugal e Galiza", "Marisa Castro / Vítor López Román · MEL Editores · 2009"),
    ("Cogumelos", "Edmund Garnweidner · Everest Editora · ISBN 972-750-418-3"),
    ("Como produzir cogumelos", "António Ferreira Borges · Litexa Editora · ISBN 978-972-578-176-0"),
    ("Pilzführer", "Sicher bestimmen, gefahrlos geniessen"),
)


def adicionar_livros(apps, schema_editor):
    fontes = apps.get_model("editorial", "Fonte").objects.using(schema_editor.connection.alias)
    for titulo, referencia in LIVROS:
        if not fontes.filter(titulo__iexact=titulo).exists():
            fontes.create(titulo=titulo, referencia=referencia)


class Migration(migrations.Migration):
    dependencies = [("editorial", "0008_cogumelo_do_artigo")]

    operations = [migrations.RunPython(adicionar_livros, migrations.RunPython.noop)]
