from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="Ksiazka",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("title", models.CharField(max_length=200, verbose_name="tytuł")),
                ("author", models.CharField(max_length=120, verbose_name="autor")),
                ("description", models.TextField(blank=True, verbose_name="opis")),
                ("year", models.PositiveSmallIntegerField(verbose_name="rok wydania")),
                ("price", models.DecimalField(decimal_places=2, max_digits=6, verbose_name="cena (zł)")),
                ("available", models.BooleanField(default=True, verbose_name="dostępna")),
                ("added_at", models.DateTimeField(auto_now_add=True, verbose_name="dodano")),
            ],
            options={
                "verbose_name": "książka",
                "verbose_name_plural": "książki",
                "ordering": ["id"],
            },
        ),
    ]
