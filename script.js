const grid = document.getElementById("grid");
const countEl = document.getElementById("count");
const qEl = document.getElementById("q");
const filterEl = document.getElementById("filter");

let books = [];

function statusLabel(status){
  return status === "borrowed" ? "взята" : "свободна";
}

function render(){
  const q = (qEl.value || "").trim().toLowerCase();
  const filter = filterEl.value;

  const filtered = books.filter(b => {
    const matchesQ = !q || (b.title || "").toLowerCase().includes(q);
    const matchesFilter =
      filter === "all" ||
      (filter === "free" && b.status === "free") ||
      (filter === "borrowed" && b.status === "borrowed");
    return matchesQ && matchesFilter;
  });

  grid.innerHTML = filtered.map(b => {
    // encodeURI нужен, чтобы кириллица/пробелы в путях нормально открывались на Pages
    const imgSrc = encodeURI(b.file);

    return `
      <article class="card">
        <img class="cover" loading="lazy" src="${imgSrc}" alt="${escapeHtml(b.title)}" />
        <div class="meta">
          <p class="title">${escapeHtml(b.id + ". " + b.title)}</p>
          <span class="badge ${b.status}">${statusLabel(b.status)}</span>
        </div>
      </article>
    `;
  }).join("");

  countEl.textContent = `Показано: ${filtered.length} / ${books.length}`;
}

function escapeHtml(s){
  return String(s)
    .replaceAll("&","&amp;")
    .replaceAll("<","&lt;")
    .replaceAll(">","&gt;")
    .replaceAll('"',"&quot;")
    .replaceAll("'","&#039;");
}

async function load(){
  const res = await fetch("./books.json", { cache: "no-store" });
  books = await res.json();
  // На всякий случай нормализуем статус:
  books = books.map(b => ({
    ...b,
    status: (b.status === "borrowed") ? "borrowed" : "free"
  }));
  render();
}

qEl.addEventListener("input", render);
filterEl.addEventListener("change", render);

load().catch(err => {
  grid.innerHTML = `<p style="color:#ff6b6b">Не смог загрузить books.json: ${escapeHtml(err.message)}</p>`;
});
