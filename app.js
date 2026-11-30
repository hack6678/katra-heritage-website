
const $ = s => document.querySelector(s);
const $$ = s => document.querySelectorAll(s);

let places = [];
let activeCategory = "All";
let itinerary = JSON.parse(localStorage.getItem("katra-itinerary") || "[]");
let modalPlace = null;
let searchTimer;
let allCache = [];

const categories = [
  "All",
  "Along the Yatra Trail",
  "Local Katra Town Temples",
  "Nearby Heritage & Scenic Gems"
];

function escapeHTML(s = "") {
  return String(s).replace(/[&<>"']/g, c => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;",
    '"': "&quot;", "'": "&#39;"
  }[c]));
}

function toast(msg) {
  let t = $("#toast");
  t.textContent = msg;
  t.classList.add("show");
  setTimeout(() => t.classList.remove("show"), 2600);
}

function renderFilters() {
  $("#filters").innerHTML = categories.map(c =>
    `<button class="filter ${c === activeCategory ? "active" : ""}" data-category="${escapeHTML(c)}">${c === "All" ? "ALL PLACES" : c.toUpperCase()}</button>`
  ).join("");
}

async function loadPlaces() {
  let url = "/api/places?category=" +
    encodeURIComponent(activeCategory) +
    "&search=" + encodeURIComponent($("#search").value);

  let res = await fetch(url);
  places = await res.json();
  renderPlaces();
}

function renderPlaces() {
  let grid = $("#placeGrid");

  if (!places.length) {
    grid.innerHTML = '<div class="empty">No places found. Try another search.</div>';
    return;
  }

  grid.innerHTML = places.map(p => `
    <article class="place-card">
      <div class="card-image" style="background-image:url('${escapeHTML(p.image_url)}')">
        <span class="card-tag">${escapeHTML(p.category)}</span>
      </div>
      <div class="card-body">
        <div class="card-kicker">${escapeHTML(p.distance_from_katra)} FROM KATRA</div>
        <h3>${escapeHTML(p.name)}</h3>
        <p>${escapeHTML(p.short_summary)}</p>
        <div class="card-facts">
          <span>${escapeHTML(p.altitude)}</span>
          <span>${escapeHTML(p.best_time.split(";")[0])}</span>
        </div>
        <button class="card-link" data-read="${p.id}">
          Read full history <span>↗</span>
        </button>
      </div>
    </article>
  `).join("");
}

$("#filters").addEventListener("click", e => {
  let b = e.target.closest("[data-category]");
  if (!b) return;

  activeCategory = b.dataset.category;
  renderFilters();
  loadPlaces();
});

$("#search").addEventListener("input", () => {
  clearTimeout(searchTimer);
  searchTimer = setTimeout(loadPlaces, 180);
});

$("#placeGrid").addEventListener("click", e => {
  let b = e.target.closest("[data-read]");
  if (!b) return;
  showPlace(+b.dataset.read);
});

function showPlace(id) {
  modalPlace = places.find(p => p.id === id) ||
              allCache.find(p => p.id === id);

  if (!modalPlace) {
    fetch("/api/places")
      .then(r => r.json())
      .then(a => {
        allCache = a;
        showPlace(id);
      });
    return;
  }

  $("#modalImage").style.backgroundImage =
    `url('${modalPlace.image_url}')`;
  $("#modalCategory").textContent = modalPlace.category;
  $("#modalTitle").textContent = modalPlace.name;

  $("#modalFacts").innerHTML = `
    <span>⌁ ${modalPlace.distance_from_katra}</span>
    <span>↟ ${modalPlace.altitude}</span>
    <span>◷ ${modalPlace.best_time}</span>
  `;

  $("#modalHistory").textContent = modalPlace.full_history;
  $("#modalTip").textContent = modalPlace.insider_tip;

  $("#savedMessage").textContent =
    itinerary.includes(id) ? "Already saved to your itinerary." : "";

  $("#saveItinerary").textContent =
    itinerary.includes(id) ? "✓ Saved to itinerary" : "＋ Save to My Itinerary";

  $("#historyModal").classList.add("open");
  $("#historyModal").setAttribute("aria-hidden", "false");
  document.body.style.overflow = "hidden";
}

$$("[data-close]").forEach(x => x.addEventListener("click", closeModal));

function closeModal() {
  $("#historyModal").classList.remove("open");
  $("#historyModal").setAttribute("aria-hidden", "true");
  document.body.style.overflow = "";
}

document.addEventListener("keydown", e => {
  if (e.key === "Escape") closeModal();
});

$("#saveItinerary").addEventListener("click", () => {
  if (!modalPlace) return;

  if (itinerary.includes(modalPlace.id)) {
    toast("This place is already in your itinerary.");
    return;
  }

  itinerary.push(modalPlace.id);
  localStorage.setItem("katra-itinerary", JSON.stringify(itinerary));

  $("#savedMessage").textContent = "Saved locally to your custom itinerary.";
  $("#saveItinerary").textContent = "✓ Saved to My Itinerary";
  toast("Added to your itinerary");
});

const milestones = [
  ["0 km", "Katra / Darshani Deori", "Traditional starting point of the walking route", "~2,500 ft"],
  ["1 km", "Ban Ganga", "First sacred stream and traditional halt", "~2,800 ft"],
  ["2.5 km", "Charan Paduka", "Footprint shrine on the uphill path", "~3,380 ft"],
  ["6 km", "Ardhkuwari", "Halfway cave shrine and rest point", "~4,800 ft"],
  ["9.5 km", "Himkoti (route dependent)", "Scenic section / facilities vary by route", "~5,200 ft"],
  ["13 km", "Shri Mata Vaishno Devi Bhawan", "Holy cave shrine and darshan", "~5,200 ft"],
  ["14.5 km", "Bhairavnath Temple", "Upper shrine; steep final approach", "~6,600 ft"]
];

$("#timeline").innerHTML = milestones.map(m => `
  <div class="milestone">
    <span class="milestone-dot"></span>
    <span class="milestone-distance">${m[0]}</span>
    <div><h3>${m[1]}</h3><p>${m[2]}</p></div>
    <span class="milestone-alt">${m[3]}</span>
  </div>
`).join("");

$("#plannerForm").addEventListener("submit", async e => {
  e.preventDefault();

  let f = new FormData(e.target);
  let payload = Object.fromEntries(f);

  payload.adults = +payload.adults;
  payload.seniors = +payload.seniors;
  payload.children = +payload.children;
  payload.days = +payload.days;

  let res = await fetch("/api/calculate-yatra", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify(payload)
  });

  let data = await res.json();

  if (data.error) {
    $("#estimate").innerHTML =
      `<p class="form-status">${escapeHTML(data.error)}</p>`;
    return;
  }

  $("#estimate").innerHTML = `
    <div class="estimate-top">
      <small>ESTIMATED GROUP TOTAL · ${data.travellers} TRAVELLER(S)</small>
      <strong>₹${data.total_estimate.toLocaleString("en-IN")}</strong>
    </div>
    ${data.breakdown.map(r => `
      <div class="estimate-row">
        <span>${escapeHTML(r.item)}</span>
        <span>₹${r.amount.toLocaleString("en-IN")}</span>
      </div>
    `).join("")}
    <div class="estimate-row">
      <span>Estimated time</span>
      <span>${escapeHTML(data.duration_estimate)}</span>
    </div>
    <p class="estimate-note">${escapeHTML(data.disclaimer)}</p>
    <strong style="font-size:10px">Packing checklist</strong>
    <ul class="packing">
      ${data.packing_advice.map(i => `<li>${escapeHTML(i)}</li>`).join("")}
    </ul>
  `;
});

async function loadReviews() {
  let r = await fetch("/api/reviews");
  let reviews = await r.json();

  $("#reviews").innerHTML = reviews.length
    ? reviews.map(x => `
      <article class="review">
        <div class="review-head">
          <strong>${escapeHTML(x.name || "Anonymous")}</strong>
          <span>${escapeHTML(x.kind)}</span>
        </div>
        <p>${escapeHTML(x.message)}</p>
        <time>${escapeHTML(x.created_at)}</time>
      </article>
    `).join("")
    : '<p class="no-reviews">Be the first to leave a story or tip.</p>';
}

$("#reviewForm").addEventListener("submit", async e => {
  e.preventDefault();

  let f = new FormData(e.target);
  let payload = Object.fromEntries(f);
  let btn = e.target.querySelector("button");

  btn.disabled = true;

  try {
    let r = await fetch("/api/reviews", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify(payload)
    });

    if (!r.ok) throw new Error("Could not submit. Please try again.");

    e.target.reset();
    $("#reviewStatus").textContent =
      "Thank you—your story has been shared.";

    await loadReviews();
  } catch (err) {
    $("#reviewStatus").textContent = err.message;
  } finally {
    btn.disabled = false;
  }
});

$("#menuToggle").addEventListener("click", () =>
  $("#navLinks").classList.toggle("open")
);

$("#navLinks").addEventListener("click", e => {
  if (e.target.tagName === "A")
    $("#navLinks").classList.remove("open");
});

renderFilters();
loadPlaces();
loadReviews();

fetch("/api/places")
  .then(r => r.json())
  .then(a => allCache = a);
