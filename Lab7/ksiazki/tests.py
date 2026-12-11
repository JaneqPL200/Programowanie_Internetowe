import json
import re

from django.test import TestCase, Client

from .models import Ksiazka


class ApiKsiazkiTests(TestCase):

    @classmethod
    def setUpTestData(cls):
        """
        Przygotowanie przykładowych książek
        w testowej bazie danych.
        """

        ksiazki = [
            ("Hobbit", "J.R.R. Tolkien", 1937, "39.99", True),
            ("Wiedzmin", "Andrzej Sapkowski", 1990, "45.00", True),
            ("Lalka", "Boleslaw Prus", 1890, "29.99", True),
            ("Dziady", "Adam Mickiewicz", 1823, "25.00", False),
            ("1984", "George Orwell", 1949, "35.00", True),
            ("Zbrodnia i kara", "Fiodor Dostojewski", 1866, "32.00", False),
        ]

        for tytul, autor, rok, cena, dostepna in ksiazki:
            Ksiazka.objects.create(
                tytul=tytul,
                autor=autor,
                opis=f"Opis książki {tytul}",
                rok_wydania=rok,
                cena=cena,
                dostepna=dostepna,
                kategoria="Inne"
            )

    def setUp(self):
        self.url = "/api/ksiazki/"

    def test_zwraca_rekordy_z_bazy(self):
        """
        Sprawdza, czy API zwraca książki z bazy danych.
        """

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)

        data = response.json()

        self.assertIn("items", data)
        self.assertIn("count", data)
        self.assertGreaterEqual(data["count"], 6)

    def test_filtr_available(self):
        """
        Sprawdza filtrowanie książek według dostępności.
        """

        response = self.client.get(
            self.url,
            {"dostepna": "false"}
        )

        self.assertEqual(response.status_code, 200)

        data = response.json()

        self.assertGreater(len(data["items"]), 0)

        for ksiazka in data["items"]:
            self.assertFalse(ksiazka["dostepna"])

    def test_zly_parametr(self):
        """
        Sprawdza, czy API odrzuca nieprawidłowe sortowanie.
        """

        response = self.client.get(
            self.url,
            {"sort": "nieistniejace_pole"}
        )

        self.assertEqual(response.status_code, 400)


class DodawanieKsiazekTest(TestCase):

    def setUp(self):
        """
        Przygotowanie klienta z aktywną kontrolą CSRF
        oraz pobranie tokenu z formularza.
        """

        self.client = Client(enforce_csrf_checks=True)

        self.url = "/api/ksiazki/dodaj/"

        response = self.client.get("/")

        html = response.content.decode()

        match = re.search(
            r'name="csrfmiddlewaretoken"\s+value="([^"]+)"',
            html
        )

        self.assertIsNotNone(
            match,
            "Nie znaleziono tokenu CSRF w formularzu."
        )

        self.csrf_token = match.group(1)

        self.dane = {
            "tytul": "Hobbit",
            "autor": "J.R.R. Tolkien",
            "opis": "Przygody hobbita Bilba Bagginsa.",
            "rok_wydania": 1937,
            "cena": "39.99",
            "kategoria": "Fantasy",
            "dostepna": True
        }

    def wyslij_post(self, dane, token=None):
        """
        Pomocnicza metoda wysyłająca żądanie POST.
        """

        headers = {}

        if token is not None:
            headers["HTTP_X_CSRFTOKEN"] = token

        return self.client.post(
            self.url,
            data=json.dumps(dane),
            content_type="application/json",
            **headers
        )

    def test_poprawne_dane(self):
        """
        Sprawdza poprawne dodanie książki.
        """

        response = self.wyslij_post(
            self.dane,
            self.csrf_token
        )

        self.assertEqual(response.status_code, 201)
        self.assertTrue(response.json()["ok"])

        self.assertEqual(Ksiazka.objects.count(), 1)

        ksiazka = Ksiazka.objects.get(tytul="Hobbit")

        self.assertEqual(ksiazka.autor, "J.R.R. Tolkien")

    def test_brak_wymaganego_pola(self):
        """
        Sprawdza reakcję na brak wymaganego pola.
        """

        dane = self.dane.copy()
        dane.pop("tytul")

        response = self.wyslij_post(
            dane,
            self.csrf_token
        )

        self.assertEqual(response.status_code, 400)
        self.assertFalse(response.json()["ok"])

        self.assertEqual(Ksiazka.objects.count(), 0)

    def test_niepoprawny_json(self):
        """
        Sprawdza reakcję na niepoprawny format JSON.
        """

        response = self.client.post(
            self.url,
            data="{ niepoprawny json",
            content_type="application/json",
            HTTP_X_CSRFTOKEN=self.csrf_token
        )

        self.assertEqual(response.status_code, 400)
        self.assertFalse(response.json()["ok"])

        self.assertEqual(Ksiazka.objects.count(), 0)

    def test_bledne_dane(self):
        """
        Sprawdza walidację nieprawidłowego roku wydania.
        """

        dane = self.dane.copy()
        dane["rok_wydania"] = "niepoprawny_rok"

        response = self.wyslij_post(
            dane,
            self.csrf_token
        )

        self.assertEqual(response.status_code, 400)
        self.assertFalse(response.json()["ok"])

        self.assertEqual(Ksiazka.objects.count(), 0)

    def test_brak_tokenu_csrf(self):
        """
        Sprawdza odrzucenie żądania bez tokenu CSRF.
        """

        response = self.wyslij_post(self.dane)

        self.assertEqual(response.status_code, 403)

        self.assertEqual(Ksiazka.objects.count(), 0)

    def test_bledny_token_csrf(self):
        """
        Sprawdza odrzucenie żądania z nieprawidłowym tokenem.
        """

        response = self.wyslij_post(
            self.dane,
            "niepoprawny_token"
        )

        self.assertEqual(response.status_code, 403)

        self.assertEqual(Ksiazka.objects.count(), 0)
