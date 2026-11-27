
document.addEventListener('DOMContentLoaded', function () {

    const loadButton = document.getElementById('loadButton');

    const filter = document.getElementById('filter');
    const categoryFilter = document.getElementById('categoryFilter');
    const sortFilter = document.getElementById('sortFilter');

    const booksContainer = document.getElementById('books');
    const loading = document.getElementById('loading');
    const error = document.getElementById('error');

    const itemForm = document.getElementById('item-form');
    const formMessage = document.getElementById('form-message');
    const addButton = document.getElementById('addButton');

    console.log('JavaScript został załadowany!');

    if (
        !loadButton ||
        !filter ||
        !categoryFilter ||
        !sortFilter ||
        !booksContainer ||
        !loading ||
        !error ||
        !itemForm ||
        !formMessage ||
        !addButton
    ) {
        console.error('Nie znaleziono któregoś elementu HTML!');
        return;
    }

    async function loadBooks() {

        error.classList.add('hidden');
        booksContainer.replaceChildren();

        loading.classList.remove('hidden');

        try {

            const params = new URLSearchParams();

            params.append('sort', sortFilter.value);

            if (filter.value !== 'all') {
                params.append('dostepna', filter.value);
            }

            if (categoryFilter.value !== 'all') {
                params.append('kategoria', categoryFilter.value);
            }

            const url = '/api/ksiazki/?' + params.toString();

            console.log('Wysyłanie żądania:', url);

            const response = await fetch(url);

            if (!response.ok) {
                throw new Error('Błąd serwera: ' + response.status);
            }

            const data = await response.json();

            console.log('Otrzymane dane:', data);

            if (!Array.isArray(data.items)) {
                throw new Error('Nieprawidłowy format danych API.');
            }

            if (data.items.length === 0) {

                error.textContent =
                    'Brak książek spełniających wybrane kryteria.';

                error.classList.remove('hidden');

                return;
            }

            data.items.forEach(book => {

                const card = document.createElement('div');
                card.classList.add('book');

                if (book.dostepna === false) {
                    card.classList.add('unavailable');
                }

                const title = document.createElement('h2');
                title.textContent = book.tytul;

                const author = document.createElement('p');
                author.classList.add('author');
                author.textContent = 'Autor: ' + book.autor;

                const year = document.createElement('p');
                year.textContent = 'Rok wydania: ' + book.rok_wydania;

                const category = document.createElement('p');
                category.textContent = 'Kategoria: ' + book.kategoria;

                const date = document.createElement('p');
                date.textContent = 'Data dodania: ' + book.data_dodania;

                const description = document.createElement('p');
                description.classList.add('desc');
                description.textContent = 'Opis: ' + book.opis;

                const price = document.createElement('p');
                price.textContent =
                    'Cena: ' + Number(book.cena).toFixed(2) + ' zł';

                const availability = document.createElement('span');
                availability.classList.add('badge');

                if (book.dostepna === true) {

                    availability.textContent = 'Dostępna';

                } else {

                    availability.textContent = 'Niedostępna';
                    availability.classList.add('no');

                }

                card.append(
                    title,
                    author,
                    year,
                    category,
                    date,
                    description,
                    price,
                    availability
                );

                booksContainer.appendChild(card);

            });

        } catch (err) {

            console.error('Błąd podczas pobierania książek:', err);

            error.textContent =
                'Nie udało się pobrać danych: ' + err.message;

            error.classList.remove('hidden');

        } finally {

            loading.classList.add('hidden');

        }
    }

    function showFormMessage(message, isError = false) {

        formMessage.textContent = message;

        formMessage.classList.remove('hidden');
        formMessage.classList.add('status');

        formMessage.classList.toggle('error', isError);
    }


    itemForm.addEventListener('submit', async function (event) {

        event.preventDefault();

        formMessage.classList.add('hidden');

        addButton.disabled = true;
        addButton.textContent = 'Dodawanie...';

        try {

            const formData = new FormData(itemForm);

            const csrf = itemForm.querySelector(
                '[name=csrfmiddlewaretoken]'
            ).value;

            const data = {
                tytul: formData.get('tytul'),
                autor: formData.get('autor'),
                opis: formData.get('opis'),
                rok_wydania: Number(formData.get('rok_wydania')),
                cena: formData.get('cena'),
                kategoria: formData.get('kategoria'),
                dostepna: formData.get('dostepna') === 'true'
            };

            console.log('Wysyłane dane:', data);

            const response = await fetch('/api/ksiazki/dodaj/', {

                method: 'POST',

                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': csrf
                },

                body: JSON.stringify(data)

            });

            const result = await response.json();

            if (!response.ok) {

                throw new Error(
                    result.error || 'Nie udało się dodać książki.'
                );

            }

            showFormMessage(
                result.message || 'Książka została dodana.',
                false
            );

            itemForm.reset();

            await loadBooks();

        } catch (err) {

            console.error('Błąd formularza:', err);

            showFormMessage(
                'Nie udało się dodać książki: ' + err.message,
                true
            );

        } finally {

            addButton.disabled = false;
            addButton.textContent = 'Dodaj książkę';

        }

    });


    loadButton.addEventListener('click', loadBooks);


    loadBooks();

});