"use strict";

document.documentElement.classList.add("js");
const sidebar = document.querySelector("#sidebar");
const menu = document.querySelector(".menu-toggle");
const search = document.querySelector("#chart-search");
const count = document.querySelector("#chart-count");
const directoryGroups = [...sidebar.querySelectorAll(".nav-group")];
const galleryGroups = [...document.querySelectorAll(".chart-group")];
const chartLinks = [...sidebar.querySelectorAll(".nav-link")];
let expandedBeforeSearch = null;

// Links shared from the original hash-based site still open their chart pages.
if (galleryGroups.length && location.hash) {
  const oldChart = document.getElementById("entry-" + location.hash.slice(1));
  if (oldChart) location.replace(oldChart.href);
}

function setMenu(open, focus) {
  sidebar.classList.toggle("is-open", open);
  menu.setAttribute("aria-expanded", String(open));
  if (focus) (open ? search : menu).focus();
}

function normalize(value) {
  return value.toLowerCase().normalize("NFKC").replace(/[\s–—-]+/g, "");
}

function filter() {
  const query = normalize(search.value.trim());
  const match = item => normalize(item.dataset.search).includes(query);
  let visible = 0;

  if (query && expandedBeforeSearch === null) {
    expandedBeforeSearch = new Set(directoryGroups.filter(group => group.open));
  }
  for (const link of chartLinks) {
    const shown = match(link);
    link.closest("li").hidden = !shown;
    if (shown) visible++;
  }
  for (const group of directoryGroups) {
    group.hidden = !group.querySelector("li:not([hidden])");
    if (query) group.open = !group.hidden;
    else if (expandedBeforeSearch !== null) group.open = expandedBeforeSearch.has(group);
  }
  if (!query) expandedBeforeSearch = null;
  for (const group of galleryGroups) {
    for (const tile of group.querySelectorAll(".chart-tile")) tile.hidden = !match(tile);
    group.hidden = !group.querySelector(".chart-tile:not([hidden])");
  }

  document.body.classList.toggle("is-filtering", Boolean(query));
  document.querySelector("#empty-directory").hidden = visible > 0;
  const emptyResults = document.querySelector("#empty-results");
  if (emptyResults) emptyResults.hidden = visible > 0;
  count.textContent = visible + " 张";
}

search.parentElement.hidden = false;
search.addEventListener("input", filter);
menu.addEventListener("click", () => setMenu(menu.getAttribute("aria-expanded") === "false", true));

document.addEventListener("keydown", event => {
  if (event.key === "Escape" && sidebar.classList.contains("is-open")) setMenu(false, true);
});

document.addEventListener("click", event => {
  if (sidebar.classList.contains("is-open") && !event.target.closest("#sidebar, .menu-toggle")) {
    setMenu(false, false);
  }
});

const active = sidebar.querySelector(".nav-link[aria-current]");
if (active && active.offsetTop + active.offsetHeight > sidebar.clientHeight) {
  sidebar.scrollTop = active.offsetTop - sidebar.clientHeight * .55;
}
