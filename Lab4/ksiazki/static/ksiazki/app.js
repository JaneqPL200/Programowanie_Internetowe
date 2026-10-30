(function () {
  "use strict";

  const API_URL = "/api/ksiazki/";

  const loadBtn = document.getElementById("load-btn");
  const filterSelect = document.getElementById("filter-available");
  const loadingEl = document.getElementById("status-loading");
  const errorEl = document.getElementById("status-error");
  const emptyEl = document.getElementById("status-empty");
  const summaryEl = document.getElementById("summary");
  const resultsEl = document.getElementById("results");

  function resetView() {
    errorEl.hidden = true;
    emptyEl.hidden = true;
    summaryEl.hidden = true;
    resultsEl.replaceChildren();
  }

  function el(tag, className, text) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined) node.textContent = text;
    return node;
  }

  function renderBook(book) {
    const li = el("li", "book" + (book.available ? "" : " unavailable"));
    li.appendChild(el("h2", "", book.title));
    li.appendChild(el("p", "author", book.author));
    if (book.description) li.appendChild(el("p", "desc", book.description));

    const meta = el("div", "meta");
    meta.appendChild(el("span", "", "Rok: " + book.year));
    meta.appendChild(el("span", "", "Cena: " + book.price.toFixed(2).replace(".", ",") + " zł"));
    meta.appendChild(
      el("span", "badge" + (book.available ? "" : " no"), book.available ? "Dostępna" : "Niedostępna")
    );
    li.appendChild(meta);
    return li;
  }

  async function loadData() {
    resetView();
    loadingEl.hidden = false;
    loadBtn.disabled = true;

    const params = new URLSearchParams();
    if (filterSelect.value) params.set("available", filterSelect.value);
    const url = params.toString() ? API_URL + "?" + params.toString() : API_URL;

    try {
      const response = await fetch(url);
      if (!response.ok) {
        throw new Error("Serwer zwrócił błąd (HTTP " + response.status + ").");
      }
      const data = await response.json();

      if (!Array.isArray(data.items) || data.items.length === 0) {
        emptyEl.hidden = false;
        return;
      }

      summaryEl.textContent = "Znaleziono książek: " + data.items.length;
      summaryEl.hidden = false;
      resultsEl.replaceChildren(...data.items.map(renderBook));
    } catch (err) {
      errorEl.textContent =
        "Nie udało się pobrać danych. " + err.message + " Spróbuj ponownie.";
      errorEl.hidden = false;
    } finally {
      loadingEl.hidden = true;
      loadBtn.disabled = false;
    }
  }

  loadBtn.addEventListener("click", loadData);
})();