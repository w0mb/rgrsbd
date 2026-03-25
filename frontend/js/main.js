const perPage = 6;
let totalCount = 0;
let currentPage = 1;

function getPageFromUrl() {
  const params = new URLSearchParams(window.location.search);
  const raw = params.get("page");
  const page = raw ? Number(raw) : 1;
  return Number.isFinite(page) && page >= 1 ? page : 1;
}

function setPageInUrl(page) {
  const params = new URLSearchParams(window.location.search);
  params.set("page", String(page));
  const next = `${window.location.pathname}?${params.toString()}`;
  window.history.replaceState({}, "", next);
}

async function loadPublications() {
    try {
        const response = await fetch(
            `${API_URL}/publications?page=${currentPage}&per_page=${perPage}`
        );
        const data = await response.json();

        totalCount = parseInt(response.headers.get("X-Total-Count")) || 0;

        renderPublications(data);
        updatePagination();
    } catch (err) {
        console.error("Ошибка загрузки:", err);
    }
}

function kindLabel(kind) {
    if (kind === "newspaper") return "Газета";
    if (kind === "magazine") return "Журнал";
    return kind;
}

function renderPublications(items) {
    const container = document.getElementById("publications");
    container.innerHTML = "";

    if (!items.length) {
        container.innerHTML = "<p>Нет публикаций</p>";
        return;
    }

    items.forEach(item => {
        const avg = item.avg_rating ?? null;
        const ratingText = avg === null ? "Нет оценок" : `★ ${Number(avg).toFixed(1)}`;

        const div = document.createElement("div");
        div.className = "card";
        div.innerHTML = `
            <h3>${item.title}</h3>
            <p>Тип: ${kindLabel(item.kind)}</p>
            <p>Рубрика: ${item.category_name}</p>
            <p>Редактор: ${item.editor_full_name}</p>
            <p>Рейтинг: ${ratingText}</p>
            <p>Просмотры: ${item.views ?? 0}</p>
            <a href="/publications/${item.id}?page=${currentPage}">Подробнее</a>
        `;

        container.appendChild(div);
    });
}

function updatePagination() {
    const pageInfo = document.getElementById("page-info");
    const totalPages = Math.ceil(totalCount / perPage);

    pageInfo.textContent = `Страница ${currentPage} из ${totalPages}`;
}

function nextPage() {
    const totalPages = Math.ceil(totalCount / perPage);

    if (currentPage < totalPages) {
        currentPage++;
        setPageInUrl(currentPage);
        loadPublications();
    }
}

function prevPage() {
    if (currentPage > 1) {
        currentPage--;
        setPageInUrl(currentPage);
        loadPublications();
    }
}

currentPage = getPageFromUrl();
setPageInUrl(currentPage);
loadPublications();