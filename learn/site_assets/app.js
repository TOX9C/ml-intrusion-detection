// Small extras for the lesson pages. Everything works without this file; it only adds conveniences.
(function () {
  var KEY = "learn-ids-read";
  function load() { try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) { return {}; } }
  function save(v) { try { localStorage.setItem(KEY, JSON.stringify(v)); } catch (e) {} }
  var read = load();

  // Reading progress: dots in the sidebar, badges on the index cards, the bar at the top.
  function paint() {
    var lessons = document.querySelectorAll(".lessons a[data-page]");
    var total = 0, done = 0;
    lessons.forEach(function (a) {
      var page = a.dataset.page;
      if (/^\d/.test(page)) { total++; if (read[page]) done++; }
      a.classList.toggle("is-read", !!read[page]);
    });
    document.querySelectorAll(".card[data-page]").forEach(function (c, i) {
      c.parentElement.style.setProperty("--i", i);
      c.classList.toggle("is-read", !!read[c.dataset.page]);
    });
    var bar = document.querySelector(".progress .bar i");
    if (bar) bar.style.width = (total ? (100 * done / total) : 0) + "%";
    var label = document.querySelector(".progress .label");
    if (label) label.textContent = done + " of " + total + " read";
    var btn = document.querySelector(".mark-read");
    if (btn) {
      var on = !!read[btn.dataset.page];
      btn.setAttribute("aria-pressed", on);
      btn.textContent = on ? "✓ Read. Click to unmark" : "Mark this lesson as read";
    }
    var cont = document.querySelector("[data-continue]");
    if (cont) {
      var next = Array.prototype.find.call(lessons, function (a) { return /^\d/.test(a.dataset.page) && !read[a.dataset.page]; });
      if (next && done > 0) { cont.href = next.getAttribute("href"); cont.textContent = "Continue with: " + next.querySelector(".t").textContent + " →"; }
      if (!next && total) { cont.textContent = "All lessons read. Review the decisions →"; cont.href = "08-decisions.html"; }
    }
  }
  var markBtn = document.querySelector(".mark-read");
  if (markBtn) markBtn.addEventListener("click", function () {
    var p = markBtn.dataset.page;
    if (read[p]) delete read[p]; else read[p] = Date.now();
    save(read); paint();
  });
  paint();

  // Light / dark switch, remembered per browser.
  var themeBtn = document.querySelector(".theme");
  if (themeBtn) themeBtn.addEventListener("click", function () {
    var root = document.documentElement;
    var dark = root.dataset.theme ? root.dataset.theme === "dark" : matchMedia("(prefers-color-scheme: dark)").matches;
    root.dataset.theme = dark ? "light" : "dark";
    try { localStorage.setItem("theme", root.dataset.theme); } catch (e) {}
  });

  // Mobile menu.
  var menu = document.querySelector(".menu"), side = document.getElementById("sidebar");
  if (menu && side) menu.addEventListener("click", function () {
    var open = side.classList.toggle("open");
    menu.setAttribute("aria-expanded", open);
  });

  // Click a chart to see it full size.
  var box = document.querySelector(".lightbox");
  document.querySelectorAll("a.zoom").forEach(function (a) {
    a.addEventListener("click", function (e) {
      if (!box || !box.showModal) return;
      e.preventDefault();
      box.querySelector("img").src = a.getAttribute("href");
      box.querySelector("img").alt = a.querySelector("img").alt;
      box.showModal();
    });
  });
  if (box) box.addEventListener("click", function (e) { if (e.target === box) box.close(); });

  // Highlight the section you're reading in "On this page".
  var links = document.querySelectorAll(".toc a");
  if (links.length && "IntersectionObserver" in window) {
    var byId = {};
    links.forEach(function (a) { byId[a.getAttribute("href").slice(1)] = a; });
    var obs = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting && byId[en.target.id]) {
          links.forEach(function (l) { l.classList.remove("active"); });
          byId[en.target.id].classList.add("active");
        }
      });
    }, { rootMargin: "0px 0px -70% 0px" });
    Object.keys(byId).forEach(function (id) { var el = document.getElementById(id); if (el) obs.observe(el); });
  }

  // Glossary filter: hide table rows that don't contain the typed word.
  var filter = document.querySelector("[data-filter]");
  if (filter) filter.addEventListener("input", function () {
    var q = filter.value.trim().toLowerCase();
    document.querySelectorAll(".prose tbody tr").forEach(function (tr) {
      tr.hidden = q && tr.textContent.toLowerCase().indexOf(q) === -1;
    });
  });
})();
