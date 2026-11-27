
import json

from decimal import Decimal, InvalidOperation

from django.shortcuts import render
from django.http import JsonResponse
from django.core.exceptions import ValidationError
from django.views.decorators.http import require_POST

from .models import Ksiazka


def index(request):
    return render(request, 'ksiazki/index.html')


# ==========================================
# GET - pobieranie książek
# ==========================================

def api_ksiazki(request):

    sortowanie = request.GET.get('sort', 'tytul')

    dozwolone_sortowanie = [
        'tytul', '-tytul',
        'cena', '-cena',
        'rok_wydania', '-rok_wydania',
        'data_dodania', '-data_dodania'
    ]

    if sortowanie not in dozwolone_sortowanie:
        return JsonResponse(
            {'error': 'Nieprawidłowy parametr sortowania'},
            status=400
        )

    ksiazki = Ksiazka.objects.all().order_by(sortowanie)

    # Filtrowanie dostępności
    dostepna = request.GET.get('dostepna')

    if dostepna == 'true':
        ksiazki = ksiazki.filter(dostepna=True)

    elif dostepna == 'false':
        ksiazki = ksiazki.filter(dostepna=False)

    elif dostepna is not None:
        return JsonResponse(
            {'error': 'Nieprawidłowa wartość parametru dostepna'},
            status=400
        )

    # Filtrowanie kategorii
    kategoria = request.GET.get('kategoria')

    if kategoria:
        ksiazki = ksiazki.filter(kategoria=kategoria)

    # Ograniczenie liczby wyników
    limit = request.GET.get('limit')

    if limit:
        try:
            limit = int(limit)

            if limit < 1 or limit > 100:
                raise ValueError

            ksiazki = ksiazki[:limit]

        except ValueError:
            return JsonResponse(
                {'error': 'Limit musi być liczbą od 1 do 100'},
                status=400
            )

    dane = []

    for ksiazka in ksiazki:

        dane.append({
            'id': ksiazka.id,
            'tytul': ksiazka.tytul,
            'autor': ksiazka.autor,
            'opis': ksiazka.opis,
            'rok_wydania': ksiazka.rok_wydania,
            'cena': float(ksiazka.cena),
            'dostepna': ksiazka.dostepna,
            'kategoria': ksiazka.kategoria,
            'data_dodania': ksiazka.data_dodania.isoformat()
        })

    return JsonResponse({
        'items': dane,
        'count': len(dane)
    })

@require_POST
def dodaj_ksiazke(request):

    try:
        dane = json.loads(request.body)

    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({
            'ok': False,
            'error': 'Niepoprawny format JSON.'
        }, status=400)

    if not isinstance(dane, dict):
        return JsonResponse({
            'ok': False,
            'error': 'Przesłane dane muszą być obiektem JSON.'
        }, status=400)

    tytul = dane.get('tytul')
    autor = dane.get('autor')
    opis = dane.get('opis')
    rok_wydania = dane.get('rok_wydania')
    cena = dane.get('cena')

    pola_tekstowe = {
        'tytul': tytul,
        'autor': autor,
        'opis': opis
    }

    for nazwa, wartosc in pola_tekstowe.items():

        if not isinstance(wartosc, str) or not wartosc.strip():
            return JsonResponse({
                'ok': False,
                'error': f'Pole {nazwa} jest wymagane.'
            }, status=400)

    tytul = tytul.strip()
    autor = autor.strip()
    opis = opis.strip()

    if len(tytul) > 200:
        return JsonResponse({
            'ok': False,
            'error': 'Tytuł może mieć maksymalnie 200 znaków.'
        }, status=400)

    if len(autor) > 100:
        return JsonResponse({
            'ok': False,
            'error': 'Autor może mieć maksymalnie 100 znaków.'
        }, status=400)

    try:
        if isinstance(rok_wydania, bool):
            raise ValueError

        rok_wydania = int(rok_wydania)

        if rok_wydania < 1 or rok_wydania > 9999:
            raise ValueError

    except (ValueError, TypeError):
        return JsonResponse({
            'ok': False,
            'error': 'Rok wydania musi być liczbą od 1 do 9999.'
        }, status=400)

    try:
        if isinstance(cena, bool):
            raise InvalidOperation

        cena = Decimal(str(cena))

        if not cena.is_finite():
            raise InvalidOperation

        if cena < 0 or cena > Decimal('9999.99'):
            raise InvalidOperation

        if cena.as_tuple().exponent < -2:
            raise InvalidOperation

    except (InvalidOperation, ValueError, TypeError):
        return JsonResponse({
            'ok': False,
            'error': 'Cena musi być liczbą od 0 do 9999.99 z maksymalnie dwoma miejscami po przecinku.'
        }, status=400)

    kategoria = dane.get('kategoria', 'Inne')

    if not isinstance(kategoria, str):
        return JsonResponse({
            'ok': False,
            'error': 'Nieprawidłowa kategoria.'
        }, status=400)

    dozwolone_kategorie = [
        wartosc for wartosc, etykieta in Ksiazka.KATEGORIE
    ]

    if kategoria not in dozwolone_kategorie:
        return JsonResponse({
            'ok': False,
            'error': 'Wybrana kategoria nie istnieje.'
        }, status=400)

    dostepna = dane.get('dostepna', True)

    if not isinstance(dostepna, bool):
        return JsonResponse({
            'ok': False,
            'error': 'Dostępność musi mieć wartość true lub false.'
        }, status=400)

    ksiazka = Ksiazka(
        tytul=tytul,
        autor=autor,
        opis=opis,
        rok_wydania=rok_wydania,
        cena=cena,
        dostepna=dostepna,
        kategoria=kategoria
    )

    try:
        ksiazka.full_clean()

    except ValidationError as blad:

        bledy = []

        for pole, komunikaty in blad.message_dict.items():
            for komunikat in komunikaty:
                bledy.append(f'{pole}: {komunikat}')

        return JsonResponse({
            'ok': False,
            'error': ' '.join(bledy)
        }, status=400)

    ksiazka.save()

    return JsonResponse({
        'ok': True,
        'message': 'Książka została pomyślnie dodana.',
        'item': {
            'id': ksiazka.id,
            'tytul': ksiazka.tytul,
            'autor': ksiazka.autor,
            'opis': ksiazka.opis,
            'rok_wydania': ksiazka.rok_wydania,
            'cena': float(ksiazka.cena),
            'dostepna': ksiazka.dostepna,
            'kategoria': ksiazka.kategoria,
            'data_dodania': ksiazka.data_dodania.isoformat()
        }
    }, status=201)