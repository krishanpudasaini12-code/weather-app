const $ = (id) => document.getElementById(id);
let current = "";

function load() {
  try { return JSON.parse(localStorage.getItem("favorites")) || []; }
  catch { return []; }
}

function store(list) {
  localStorage.setItem("favorites", JSON.stringify(list));
  renderFavorites();
}

function make(tag, text, cls = "") {
  const el = document.createElement(tag);
  el.textContent = text;
  el.className = cls;
  return el;
}

function renderFavorites() {
  const list = load();
  $("favorites").replaceChildren(...list.map((city) => {
    const li = make("li", "", "rounded-lg bg-white px-3 py-1 shadow");
    const open = make("button", city);
    const remove = make("button", "✕", "ml-2 text-red-600");
    open.onclick = () => search(city);
    remove.onclick = () => store(load().filter((c) => c !== city));
    li.append(open, remove);
    return li;
  }));
  if (!list.length) $("favorites").append(make("li", "No favorites yet."));
}

async function search(city) {
  $("spinner").classList.remove("hidden");
  $("error").classList.add("hidden");
  $("result").classList.add("hidden");
  try {
    const res = await fetch("/api/weather?city=" + encodeURIComponent(city));
    const data = await res.json();
    if (!res.ok) throw new Error(data.error);
    current = `${data.city},${data.country}`;
    $("name").textContent = `${data.city}, ${data.country}`;
    $("temp").textContent = `${data.temp}°C`;
    $("info").textContent = `${data.desc} · Humidity ${data.humidity}% · Wind ${data.wind} m/s`;
    $("days").replaceChildren(...data.days.map((d) =>
      make("div", `${d.date}\n${d.temp}°C\n${d.desc}`, "whitespace-pre-line rounded-lg bg-sky-50 p-2 text-sm")));
    $("result").classList.remove("hidden");
  } catch (err) {
    console.error(err);
    $("error").textContent = err.message;
    $("error").classList.remove("hidden");
  } finally {
    $("spinner").classList.add("hidden");
  }
}

$("form").onsubmit = (e) => {
  e.preventDefault();
  search($("city").value.trim());
};
$("save").onclick = () => {
  if (!load().includes(current)) store([...load(), current]);
};
renderFavorites();
