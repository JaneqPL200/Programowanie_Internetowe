from django.db import models


class Ksiazka(models.Model):
    title = models.CharField("tytuł", max_length=200)
    author = models.CharField("autor", max_length=120)
    description = models.TextField("opis", blank=True)
    year = models.PositiveSmallIntegerField("rok wydania")
    price = models.DecimalField("cena (zł)", max_digits=6, decimal_places=2)
    available = models.BooleanField("dostępna", default=True)
    added_at = models.DateTimeField("dodano", auto_now_add=True)

    class Meta:
        ordering = ["id"]
        verbose_name = "książka"
        verbose_name_plural = "książki"

    def __str__(self):
        return f"{self.title} — {self.author}"
