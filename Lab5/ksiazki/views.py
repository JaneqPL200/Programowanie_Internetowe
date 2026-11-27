from django.shortcuts import render
from django.http import JsonResponse
from .models import Ksiazka


def index(request):
    return render(request, 'Ksiazki/index.html')


def api_ksiazki(request):


    sortowanie = request.GET.get('sort', 'tytul')

    dozwolone_sortowanie = [
        'tytul',
        '-tytul',
        'cena',
        '-cena',
        'rok_wydania',
        '-rok_wydania',
        'data_dodania',
        '-data_dodania' 
    ]

    if sortowanie not in dozwolone_sortowanie:
        return JsonResponse(
            {'error': 'Nieprawidłowy parametr sortowania'},
            status=400
        )

    ksiazki = Ksiazka.objects.all().order_by(sortowanie)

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

    kategoria = request.GET.get('kategoria')

    if kategoria:
        ksiazki = ksiazki.filter(kategoria=kategoria)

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