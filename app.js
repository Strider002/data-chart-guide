"use strict";

const charts = chartGroups.flatMap(group =>
  group.charts.map(chart => ({ ...chart, category: group.title }))
);
const chartsById = new Map(charts.map(chart => [chart.id, chart]));
const defaultChart = "scree";
const sidebar = document.querySelector("#sidebar");
const navigation = document.querySelector("#chart-nav");
const pagination = document.querySelector("#page-navigation");
const search = document.querySelector("#chart-search");
const menuToggle = document.querySelector(".menu-toggle");
const title = document.querySelector("#chart-title");
const image = document.querySelector("#figure-image");
const main = document.querySelector("#main");
let currentChart;

function chartLink(chart, className) {
  const link = document.createElement("a");
  link.href = "#" + chart.id;
  link.className = className;
  link.dataset.chart = chart.id;
  link.textContent = chart.title;
  return link;
}

function markCurrentChart() {
  for (const link of navigation.querySelectorAll(".nav-link")) {
    if (link.dataset.chart === currentChart) link.setAttribute("aria-current", "page");
    else link.removeAttribute("aria-current");
  }
}

function renderDirectory() {
  const query = search.value.trim().toLowerCase();
  const groups = document.createDocumentFragment();
  let visibleCount = 0;

  for (const group of chartGroups) {
    const matches = group.charts.filter(chart =>
      (chart.title + " " + chart.aliases).toLowerCase().includes(query)
    );
    if (matches.length === 0) continue;

    const section = document.createElement("section");
    section.className = "nav-group";
    const label = document.createElement("h3");
    label.textContent = group.title;
    const list = document.createElement("ul");
    for (const chart of matches) {
      const item = document.createElement("li");
      item.append(chartLink(chart, "nav-link"));
      list.append(item);
    }
    section.append(label, list);
    groups.append(section);
    visibleCount += matches.length;
  }

  navigation.replaceChildren(groups);
  document.querySelector("#chart-count").textContent = visibleCount + " 张";
  document.querySelector("#no-results").hidden = visibleCount > 0;
  markCurrentChart();
}

function showChart(id) {
  const chart = chartsById.get(id);
  currentChart = id;
  title.textContent = chart.title;
  document.title = chart.title + " · 数据分析方法与图表指南";

  const content = {
    "#chart-category": chart.category,
    "#chart-intro": chart.intro,
    "#figure-title": chart.figure,
    "#figure-caption": chart.caption,
    "#chart-purpose": chart.purpose,
    "#chart-reading": chart.reading,
  };
  for (const [selector, value] of Object.entries(content)) {
    document.querySelector(selector).textContent = value;
  }

  image.alt = chart.alt;
  image.src = "assets/charts/" + id + ".png";
  document.querySelector("#figure-data").href = "assets/data/" + id + ".csv";
  const methods = chart.methods.map(method => {
    const item = document.createElement("li");
    item.textContent = method;
    return item;
  });
  document.querySelector("#chart-methods").replaceChildren(...methods);

  const index = charts.indexOf(chart);
  const neighbors = [
    [charts[index - 1], "上一张", "previous"],
    [charts[index + 1], "下一张", "next"],
  ];
  pagination.replaceChildren();
  for (const [neighbor, label, className] of neighbors) {
    if (!neighbor) continue;
    const link = chartLink(neighbor, className);
    const small = document.createElement("small");
    small.textContent = label;
    link.prepend(small);
    pagination.append(link);
  }
  markCurrentChart();
}

function chartFromHash() {
  const hash = location.hash.slice(1);
  return chartsById.has(hash) ? hash : defaultChart;
}

function setMenu(open) {
  sidebar.classList.toggle("is-open", open);
  menuToggle.setAttribute("aria-expanded", String(open));
}

search.addEventListener("input", renderDirectory);
menuToggle.addEventListener("click", () => {
  const open = menuToggle.getAttribute("aria-expanded") === "false";
  setMenu(open);
  if (open) search.focus();
});

sidebar.addEventListener("keydown", event => {
  if (event.key === "Escape" && sidebar.classList.contains("is-open")) {
    setMenu(false);
    menuToggle.focus();
  }
});

document.addEventListener("click", event => {
  if (event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
  const link = event.target.closest("a");
  if (!link) return;
  if (link.matches(".skip-link")) {
    event.preventDefault();
    setMenu(false);
    main.focus();
    main.scrollIntoView();
  } else if (link.dataset.chart || link.matches(".brand")) {
    setMenu(false);
    if (link.hash === location.hash) {
      title.focus({ preventScroll: true });
      window.scrollTo(0, 0);
    }
  }
});

window.addEventListener("hashchange", () => {
  showChart(chartFromHash());
  title.focus({ preventScroll: true });
  window.scrollTo(0, 0);
});

renderDirectory();
showChart(chartFromHash());
