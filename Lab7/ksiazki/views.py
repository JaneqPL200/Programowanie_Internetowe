import json
from decimal import Decimal, InvalidOperation

from django.core.exceptions import ValidationError
from django.http import JsonResponse
from django.views.decorators.http import require_GET, require_POST
from django.shortcuts import render

from .models import Ksiazka


def index(request):
    return render(request, 'ksiazki/index.html')


@require_GET
def api_ksiazki(request):

    dozwolone_sortowanie = [
        "tytul",
        "-tytul",
        "cena",
        "-cena",
        "rok_wydania",
        "-rok_wydania",
        "data_dodania",
        "-data_dodania"
    ]

    sortowanie = request.GET.get("sort", "tytul")

    if sortowanie not in dozwolone_sortowanie:
        return JsonResponse(
            {"error": "Nieprawidłowy parametr sortowania."},
            status=400
        )
    
    ksiazki = Ksiazka.objects.all()

    dostepnosc = request.GET.get('dostepna', 'all')

    if dostepnosc == 'true':
        ksiazki = ksiazki.filter(dostepna=True)
    elif dostepnosc == 'false':
        ksiazki = ksiazki.filter(dostepna=False)

    kategoria = request.GET.get('kategoria', 'all')

    if kategoria and kategoria != 'all':
        ksiazki = ksiazki.filter(kategoria=kategoria)

    dozwolone_sortowanie = [
        'tytul',
        '-tytul',
        'cena',
        '-cena',
        'rok_wydania',
        '-rok_wydania',
        'data_dodania',
        '-data_dodania',
    ]

    sortowanie = request.GET.get('sortowanie', '-data_dodania')

    if sortowanie not in dozwolone_sortowanie:
        sortowanie = '-data_dodania'

    ksiazki = ksiazki.order_by(sortowanie)

    limit = request.GET.get('limit')

    if limit:
        try:
            limit = int(limit)
            if limit > 0:
                ksiazki = ksiazki[:limit]
        except ValueError:
            pass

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
            'data_dodania': ksiazka.data_dodania.isoformat(),
        })

    return JsonResponse({
        'items': dane,
        'count': len(dane),
    })


@require_POST
def dodaj_ksiazke(request):
    # Odczyt i sprawdzenie poprawności JSON.
    try:
        dane = json.loads(request.body)
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({
            'ok': False,
            'error': 'Przesłano niepoprawny format JSON.',
        }, status=400)

    if not isinstance(dane, dict):
        return JsonResponse({
            'ok': False,
            'error': 'Dane muszą być obiektem JSON.',
        }, status=400)

    tytul = dane.get('tytul')
    autor = dane.get('autor')
    opis = dane.get('opis')
    rok_wydania = dane.get('rok_wydania')
    cena = dane.get('cena')
    kategoria = dane.get('kategoria', 'Inne')
    dostepna = dane.get('dostepna', True)

    wymagane_pola = {
        'tytul': tytul,
        'autor': autor,
        'opis': opis,
    }

    for nazwa, wartosc in wymagane_pola.items():
        if not isinstance(wartosc, str) or not wartosc.strip():
            return JsonResponse({
                'ok': False,
                'error': f'Pole "{nazwa}" jest wymagane.',
            }, status=400)

    if len(tytul) > 200:
        return JsonResponse({
            'ok': False,
            'error': 'Tytuł może mieć maksymalnie 200 znaków.',
        }, status=400)

    if len(autor) > 100:
        return JsonResponse({
            'ok': False,
            'error': 'Autor może mieć maksymalnie 100 znaków.',
        }, status=400)

    if isinstance(rok_wydania, bool):
        return JsonResponse({
            'ok': False,
            'error': 'Rok wydania musi być liczbą.',
        }, status=400)

    try:
        rok_wydania = int(rok_wydania)
    except (TypeError, ValueError):
        return JsonResponse({
            'ok': False,
            'error': 'Rok wydania musi być poprawną liczbą całkowitą.',
        }, status=400)

    if rok_wydania < 1 or rok_wydania > 9999:
        return JsonResponse({
            'ok': False,
            'error': 'Rok wydania musi mieścić się w zakresie 1–9999.',
        }, status=400)

    if isinstance(cena, bool) or cena is None:
        return JsonResponse({
            'ok': False,
            'error': 'Cena jest wymagana i musi być liczbą.',
        }, status=400)

    try:
        cena = Decimal(str(cena))
    except (InvalidOperation, TypeError, ValueError):
        return JsonResponse({
            'ok': False,
            'error': 'Cena ma niepoprawny format.',
        }, status=400)

    if not cena.is_finite() or cena < 0 or cena > Decimal('9999.99'):
        return JsonResponse({
            'ok': False,
            'error': 'Cena musi mieścić się w zakresie 0–9999.99.',
        }, status=400)

    if cena.as_tuple().exponent < -2:
        return JsonResponse({
            'ok': False,
            'error': 'Cena może mieć maksymalnie dwa miejsca po przecinku.',
        }, status=400)

    dozwolone_kategorie = [
        wartosc
        for wartosc, etykieta
        in Ksiazka._meta.get_field('kategoria').choices
    ]

    if kategoria not in dozwolone_kategorie:
        return JsonResponse({
            'ok': False,
            'error': 'Wybrano nieprawidłową kategorię.',
        }, status=400)

    if not isinstance(dostepna, bool):
        return JsonResponse({
            'ok': False,
            'error': 'Pole dostępności musi mieć wartość true lub false.',
        }, status=400)

    ksiazka = Ksiazka(
        tytul=tytul.strip(),
        autor=autor.strip(),
        opis=opis.strip(),
        rok_wydania=rok_wydania,
        cena=cena,
        kategoria=kategoria,
        dostepna=dostepna,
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
            'error': ' '.join(bledy),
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
            'data_dodania': ksiazka.data_dodania.isoformat(),
        },
    }, status=201)


@require_GET
def cors_test(request):
    return JsonResponse({
        'message': 'Odpowiedz z Django',
        'status': 'ok',
    })
