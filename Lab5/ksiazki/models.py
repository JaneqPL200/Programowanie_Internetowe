
from django.db import models
from django.utils import timezone


class Ksiazka(models.Model):

    KATEGORIE = [
        ('Fantasy', 'Fantasy'),
        ('Science Fiction', 'Science Fiction'),
        ('Kryminał', 'Kryminał'),
        ('Romans', 'Romans'),
        ('Klasyka', 'Klasyka'),
        ('Inne', 'Inne'),
    ]

    tytul = models.CharField(max_length=200)
    autor = models.CharField(max_length=100)
    opis = models.TextField()
    rok_wydania = models.IntegerField()
    cena = models.DecimalField(max_digits=6, decimal_places=2)
    dostepna = models.BooleanField(default=True)

    data_dodania = models.DateField(default=timezone.localdate)
    kategoria = models.CharField(
        max_length=30,
        choices=KATEGORIE,
        default='Inne'
    )

    def __str__(self):
        return f"{self.tytul} – {self.autor} ({self.kategoria})"
