
document.addEventListener('DOMContentLoaded', () => {
    const booksContainer = document.getElementById('books');
    const filter = document.getElementById('filter');
    const categoryFilter = document.getElementById('categoryFilter');
    const sortFilter = document.getElementById('sortFilter');
    const loadButton = document.getElementById('loadButton');

    const itemForm = document.getElementById('item-form');
    const addButton = document.getElementById('addButton');
    const formMessage = document.getElementById('form-message');

    const loading = document.getElementById('loading');
    const error = document.getElementById('error');

    function showFormMessage(message, isError = false) {
        formMessage.textContent = message;
        formMessage.classList.remove('hidden');
        formMessage.classList.add('status');
        formMessage.classList.toggle('error', isError);
    }

    function hideFormMessage() {
        formMessage.textContent = '';
        formMessage.classList.add('hidden');
        formMessage.classList.remove('error');
    }

    function createBookCard(book) {
        const card = document.createElement('article');
        card.classList.add('book');

        if (!book.dostepna) {
            card.classList.add('unavailable');
        }

        const title = document.createElement('h3');
        title.textContent = book.tytul;

        const author = document.createElement('p');
        author.textContent = `Autor: ${book.autor}`;

        const description = document.createElement('p');
        description.textContent = book.opis;

        const year = document.createElement('p');
        year.textContent = `Rok wydania: ${book.rok_wydania}`;

        const price = document.createElement('p');
        price.textContent = `Cena: ${Number(book.cena).toFixed(2)} zł`;

        const category = document.createElement('p');
        category.textContent = `Kategoria: ${book.kategoria}`;

        const date = document.createElement('p');
        date.textContent = `Data dodania: ${book.data_dodania}`;

        const availability = document.createElement('span');
        availability.classList.add('badge');

        if (book.dostepna) {
            availability.textContent = 'Dostępna';
        } else {
            availability.textContent = 'Niedostępna';
            availability.classList.add('no');
        }

        card.appendChild(title);
        card.appendChild(author);
        card.appendChild(description);
        card.appendChild(year);
        card.appendChild(price);
        card.appendChild(category);
        card.appendChild(date);
        card.appendChild(availability);

        return card;
    }

    async function loadBooks() {
        loading.classList.remove('hidden');
        error.classList.add('hidden');
        booksContainer.replaceChildren();

        const params = new URLSearchParams();

        if (filter.value === 'available') {
            params.set('dostepna', 'true');
        } else if (filter.value === 'unavailable') {
            params.set('dostepna', 'false');
        } else {
            params.set('dostepna', 'all');
        }

        if (categoryFilter.value !== 'all') {
            params.set('kategoria', categoryFilter.value);
        } else {
            params.set('kategoria', 'all');
        }

        params.set('sortowanie', sortFilter.value);

        try {
            const response = await fetch(
                `/api/ksiazki/?${params.toString()}`
            );

            if (!response.ok) {
                throw new Error(`Błąd serwera: HTTP ${response.status}`);
            }

            const result = await response.json();

            booksContainer.replaceChildren();

            if (!result.items || result.items.length === 0) {
                const emptyMessage = document.createElement('p');
                emptyMessage.textContent = 'Brak książek do wyświetlenia.';
                booksContainer.appendChild(emptyMessage);
                return;
            }

            result.items.forEach(book => {
                booksContainer.appendChild(createBookCard(book));
            });

        } catch (err) {
            console.error('Błąd pobierania książek:', err);
            error.textContent = 'Nie udało się pobrać książek.';
            error.classList.remove('hidden');
        } finally {
            loading.classList.add('hidden');
        }
    }

    itemForm.addEventListener('submit', async (event) => {
        event.preventDefault();
        hideFormMessage();

        addButton.disabled = true;

        const formData = new FormData(itemForm);

        const csrfInput = itemForm.querySelector(
            '[name=csrfmiddlewaretoken]'
        );

        if (!csrfInput) {
            showFormMessage('Nie znaleziono tokenu CSRF.', true);
            addButton.disabled = false;
            return;
        }

        const csrfToken = csrfInput.value;

        const data = {
            tytul: formData.get('tytul'),
            autor: formData.get('autor'),
            opis: formData.get('opis'),
            rok_wydania: Number(formData.get('rok_wydania')),
            cena: formData.get('cena'),
            kategoria: formData.get('kategoria'),
            dostepna: formData.get('dostepna') === 'true'
        };

        try {
            const response = await fetch('/api/ksiazki/dodaj/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': csrfToken
                },
                body: JSON.stringify(data)
            });

            const result = await response.json();

            if (!response.ok) {
                throw new Error(
                    result.error || `Błąd HTTP ${response.status}`
                );
            }

            showFormMessage(
                result.message || 'Książka została dodana.'
            );

            itemForm.reset();

            await loadBooks();

        } catch (err) {
            console.error('Błąd dodawania książki:', err);
            showFormMessage(err.message, true);
        } finally {
            addButton.disabled = false;
        }
    });

    loadButton.addEventListener('click', loadBooks);
    filter.addEventListener('change', loadBooks);
    categoryFilter.addEventListener('change', loadBooks);
    sortFilter.addEventListener('change', loadBooks);

    loadBooks();
});
