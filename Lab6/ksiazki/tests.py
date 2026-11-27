from django.test import TestCase
from django.urls import reverse

from .models import Ksiazka


class ApiKsiazkiTests(TestCase):
    def test_zwraca_rekordy_z_bazy(self):
        response = self.client.get(reverse("api_ksiazki"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "application/json")
        data = response.json()
        self.assertGreaterEqual(data["count"], 6)
        for field in ("id", "title", "author", "year", "price", "available"):
            self.assertIn(field, data["items"][0])

    def test_filtr_available(self):
        Ksiazka.objects.create(
            title="Test", author="Autor", year=2000, price="10.00", available=False
        )
        data = self.client.get(reverse("api_ksiazki"), {"available": "true"}).json()
        self.assertTrue(all(item["available"] for item in data["items"]))
        data = self.client.get(reverse("api_ksiazki"), {"available": "false"}).json()
        self.assertTrue(all(not item["available"] for item in data["items"]))

    def test_zly_parametr(self):
        response = self.client.get(reverse("api_ksiazki"), {"available": "może"})
        self.assertEqual(response.status_code, 400)
