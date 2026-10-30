from django.http import JsonResponse
from django.shortcuts import render

from .models import Ksiazka

TRUE_VALUES = {"true", "1"}
FALSE_VALUES = {"false", "0"}


def index(request):
    return render(request, "ksiazki/index.html")


def api_ksiazki(request):
    """GET /api/ksiazki/            -> wszystkie książki
    GET /api/ksiazki/?available=true  -> tylko dostępne
    GET /api/ksiazki/?available=false -> tylko niedostępne
    """
    queryset = Ksiazka.objects.all()

    available = request.GET.get("available")
    if available not in (None, ""):
        value = available.lower()
        if value in TRUE_VALUES:
            queryset = queryset.filter(available=True)
        elif value in FALSE_VALUES:
            queryset = queryset.filter(available=False)
        else:
            return JsonResponse(
                {"error": "Parametr 'available' przyjmuje wartości: true lub false."},
                status=400,
                json_dumps_params={"ensure_ascii": False},
            )

    items = [
        {
            "id": book.id,
            "title": book.title,
            "author": book.author,
            "description": book.description,
            "year": book.year,
            "price": float(book.price),
            "available": book.available,
        }
        for book in queryset
    ]

    return JsonResponse(
        {"count": len(items), "items": items},
        json_dumps_params={"ensure_ascii": False},
    )
