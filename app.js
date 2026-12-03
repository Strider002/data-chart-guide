"use strict";

document.documentElement.classList.add("js");
const sidebar = document.querySelector("#sidebar");
const menu = document.querySelector(".menu-toggle");
const search = document.querySelector("#chart-search");
const count = document.querySelector("#chart-count");
const directoryGroups = [...sidebar.querySelectorAll(".nav-group")];
const galleryGroups = [...document.querySelectorAll(".chart-group")];
const chartLinks = [...sidebar.querySelectorAll(".nav-link")];
const tools = document.querySelector("#catalog-tools");
const homeSearch = document.querySelector("#home-search");
const maxStars = document.querySelector("#filter-stars");
const minClarity = document.querySelector("#filter-clarity");
const dimension = document.querySelector("#filter-dimension");
const clear = document.querySelector("#clear-filters");
const resultsCount = document.querySelector("#filter-count");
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
  const terms = search.value.trim().split(/\s+/).map(normalize).filter(Boolean);
  const stars = Number(maxStars?.value ?? 5);
  const clarity = Number(minClarity?.value ?? 0);
  const view = dimension?.value ?? "";
  const activeFilter = Boolean(terms.length || view || stars < 5 || clarity);
  const match = item => {
    const searchable = normalize(item.dataset.search);
    return terms.every(term => searchable.includes(term))
      && Number(item.dataset.stars) <= stars
      && Number(item.dataset.clarity) >= clarity
      && (!view || item.dataset.dimension === view);
  };
  let visible = 0;

  if (activeFilter && expandedBeforeSearch === null) {
    expandedBeforeSearch = new Set(directoryGroups.filter(group => group.open));
  }
  for (const link of chartLinks) {
    const shown = match(link);
    link.closest("li").hidden = !shown;
    if (shown) visible++;
  }
  for (const group of directoryGroups) {
    group.hidden = !group.querySelector("li:not([hidden])");
    if (activeFilter) group.open = !group.hidden;
    else if (expandedBeforeSearch !== null) group.open = expandedBeforeSearch.has(group);
  }
  if (!activeFilter) expandedBeforeSearch = null;
  for (const group of galleryGroups) {
    for (const tile of group.querySelectorAll(".chart-tile")) tile.hidden = !match(tile);
    group.hidden = !group.querySelector(".chart-tile:not([hidden])");
  }

  document.querySelector("#empty-directory").hidden = visible > 0;
  const emptyResults = document.querySelector("#empty-results");
  if (emptyResults) emptyResults.hidden = visible > 0;
  count.textContent = visible + " 张";
  if (resultsCount) resultsCount.textContent = visible + " 张";
  if (clear) clear.hidden = !activeFilter;
}

search.parentElement.hidden = false;
search.addEventListener("input", () => {
  if (homeSearch) homeSearch.value = search.value;
  filter();
});
if (tools) {
  tools.hidden = false;
  homeSearch.addEventListener("input", () => {
    search.value = homeSearch.value;
    filter();
  });
  maxStars.addEventListener("change", filter);
  minClarity.addEventListener("change", filter);
  dimension.addEventListener("change", filter);
  clear.addEventListener("click", () => {
    homeSearch.value = search.value = dimension.value = "";
    maxStars.value = "5";
    minClarity.value = "0";
    filter();
    homeSearch.focus();
  });
}

const camera = document.querySelector(".camera");
if (camera) {
  camera.hidden = false;
  const exampleImage = document.querySelector("#example-image");
  const options = [...camera.querySelectorAll("button")];
  for (const option of options) {
    option.addEventListener("click", () => {
      exampleImage.src = option.dataset.image;
      for (const button of options) button.setAttribute("aria-pressed", String(button === option));
    });
  }
}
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
