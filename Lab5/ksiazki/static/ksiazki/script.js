
document.addEventListener('DOMContentLoaded', function () {

    const loadButton = document.getElementById('loadButton');

    const filter = document.getElementById('filter');
    const categoryFilter = document.getElementById('categoryFilter');
    const sortFilter = document.getElementById('sortFilter');

    const booksContainer = document.getElementById('books');
    const loading = document.getElementById('loading');
    const error = document.getElementById('error');

    console.log("JavaScript został załadowany!");

    if (!loadButton || !filter || !categoryFilter ||
        !sortFilter || !booksContainer || !loading || !error) {

        console.error("Nie znaleziono któregoś elementu HTML!");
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

            console.log("Wysyłanie żądania:", url);

            const response = await fetch(url);

            if (!response.ok) {
                throw new Error("Błąd serwera: " + response.status);
            }

            const data = await response.json();

            console.log("Otrzymane dane:", data);

            if (!Array.isArray(data.items)) {
                throw new Error("Nieprawidłowy format danych API.");
            }

            if (data.items.length === 0) {

                error.textContent = "Brak książek spełniających wybrane kryteria.";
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
                author.textContent = 'Autor: ' + book.autor;

                const year = document.createElement('p');
                year.textContent = 'Rok wydania: ' + book.rok_wydania;

                const category = document.createElement('p');
                category.textContent = 'Kategoria: ' + book.kategoria;

                const date = document.createElement('p');
                date.textContent = 'Data dodania: ' + book.data_dodania;

                const description = document.createElement('p');
                description.textContent = 'Opis: ' + book.opis;

                const price = document.createElement('p');
                price.textContent = 'Cena: ' + Number(book.cena).toFixed(2) + ' zł';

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

            console.error("Błąd podczas pobierania książek:", err);

            error.textContent = 'Nie udało się pobrać danych: ' + err.message;
            error.classList.remove('hidden');

        } finally {

            loading.classList.add('hidden');

        }
    }

    loadButton.addEventListener('click', loadBooks);

    loadBooks();
});