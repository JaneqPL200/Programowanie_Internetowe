# Biblioteka – Django + fetch() (Laboratorium B)

## Uruchomienie
```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate         # tworzy tabelę i wczytuje 8 książek
python manage.py createsuperuser # konto do panelu admina
python manage.py runserver
```

- Strona główna:      http://127.0.0.1:8000/
- API:                http://127.0.0.1:8000/api/ksiazki/
- API z filtrem:      http://127.0.0.1:8000/api/ksiazki/?available=true
- Panel admina:       http://127.0.0.1:8000/admin/
- Testy:              `python manage.py test`
