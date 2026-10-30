from django.db import migrations

KSIAZKI = [
    ("Pan Tadeusz", "Adam Mickiewicz", "Epopeja narodowa o szlachcie z Soplicowa i ostatnim zajeździe na Litwie.", 1834, "29.90", True),
    ("Lalka", "Bolesław Prus", "Powieść o Stanisławie Wokulskim, kupcu zakochanym w arystokratce Izabeli Łęckiej.", 1890, "39.90", True),
    ("Quo vadis", "Henryk Sienkiewicz", "Rzym za czasów Nerona i historia miłości Winicjusza i Ligii.", 1896, "34.50", False),
    ("Chłopi", "Władysław Reymont", "Rok z życia wsi Lipce, opowiedziany w rytmie pór roku.", 1904, "44.00", True),
    ("Ferdydurke", "Witold Gombrowicz", "Groteskowa powieść o dojrzewaniu, formie i uwięzieniu w cudzych oczekiwaniach.", 1937, "32.00", True),
    ("Solaris", "Stanisław Lem", "Naukowcy badają planetę pokrytą oceanem, który potrafi czytać ludzkie myśli.", 1961, "36.90", False),
    ("Wiedźmin: Ostatnie życzenie", "Andrzej Sapkowski", "Zbiór opowiadań o Geralcie z Rivii, łowcy potworów.", 1993, "42.00", True),
    ("Dom dzienny, dom nocny", "Olga Tokarczuk", "Mozaika opowieści z pogranicza polsko-czeskiego.", 1998, "38.50", True),
]


def dodaj_ksiazki(apps, schema_editor):
    Ksiazka = apps.get_model("ksiazki", "Ksiazka")
    for title, author, description, year, price, available in KSIAZKI:
        Ksiazka.objects.create(
            title=title,
            author=author,
            description=description,
            year=year,
            price=price,
            available=available,
        )


def usun_ksiazki(apps, schema_editor):
    Ksiazka = apps.get_model("ksiazki", "Ksiazka")
    Ksiazka.objects.filter(title__in=[k[0] for k in KSIAZKI]).delete()


class Migration(migrations.Migration):

    dependencies = [
        ("ksiazki", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(dodaj_ksiazki, usun_ksiazki),
    ]
