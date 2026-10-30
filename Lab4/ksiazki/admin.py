from django.contrib import admin

from .models import Ksiazka


@admin.register(Ksiazka)
class KsiazkaAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "year", "price", "available")
    list_filter = ("available", "year")
    search_fields = ("title", "author")
