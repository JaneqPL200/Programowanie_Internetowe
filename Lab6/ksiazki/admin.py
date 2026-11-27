from django.contrib import admin
from .models import Ksiazka


@admin.register(Ksiazka)
class KsiazkaAdmin(admin.ModelAdmin):

    list_display = (
        'tytul',
        'autor',
        'rok_wydania',
        'cena',
        'dostepna',
        'kategoria',
        'data_dodania'
    )

    list_filter = (
        'dostepna',
        'kategoria',
        'rok_wydania',
        'data_dodania'
    )

    search_fields = ('tytul', 'autor')

    date_hierarchy = 'data_dodania'

    ordering = ('-data_dodania',)