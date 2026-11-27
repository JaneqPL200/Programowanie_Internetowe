
from django.urls import path
from . import views


urlpatterns = [
    path('', views.index, name='index'),

    path(
        'api/ksiazki/',
        views.api_ksiazki,
        name='api_ksiazki'
    ),

    path(
        'api/ksiazki/dodaj/',
        views.dodaj_ksiazke,
        name='dodaj_ksiazke'
    ),
]
