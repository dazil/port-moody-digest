(function () {
  var form = document.getElementById("search-form"), box = form.elements.q;
  var out = document.getElementById("results"), note = document.getElementById("search-note");
  var root = form.dataset.root, rows = null, LIMIT = 60;
  var fold = function (s) { return (s || "").toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/[’']/g, ""); };
  var make = function (tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; e.textContent = text; return e; };

  function run() {
    var q = box.value.trim(), words = fold(q).split(/[^a-z0-9]+/).filter(Boolean);
    out.textContent = "";
    if (!words.length) { note.textContent = ""; return; }
    var hits = [];
    rows.forEach(function (r) {
      var score = 0;
      for (var i = 0; i < words.length; i++) {
        if (r.ft.indexOf(" " + words[i]) >= 0) score += 3;
        else if (r.fx.indexOf(" " + words[i]) >= 0) score += 1;
        else return;
      }
      if (r.k === "City service") score += 100;
      hits.push([score, r]);
    });
    hits.sort(function (a, b) { return b[0] - a[0] || (a[1].d < b[1].d ? 1 : a[1].d > b[1].d ? -1 : 0); });
    note.textContent = hits.length ? hits.length + (hits.length === 1 ? " result" : " results") +
      (hits.length > LIMIT ? ", showing the first " + LIMIT : "") + " for “" + q + "”"
      : "Nothing found for “" + q + "”. Try fewer or different words.";
    hits.slice(0, LIMIT).forEach(function (h) {
      var r = h[1], li = document.createElement("li"), a = make("a", "headline", r.t);
      if (/^https?:/.test(r.u)) { a.href = r.u; a.target = "_blank"; a.rel = "noopener"; }
      else a.href = root + r.u;
      li.appendChild(a);
      var day = r.d ? new Date(r.d + "T12:00:00").toLocaleDateString("en-CA", {year: "numeric", month: "short", day: "numeric"}) : "";
      li.appendChild(make("span", "credit", [r.k, r.b, day].filter(Boolean).join(" · ")));
      if (r.x) li.appendChild(make("p", "snippet", r.x));
      out.appendChild(li);
    });
  }

  box.value = new URLSearchParams(location.search).get("q") || "";
  note.textContent = "Loading…";
  fetch(root + "search.json").then(function (r) { if (!r.ok) throw r.status; return r.json(); }).then(function (data) {
    rows = data;
    rows.forEach(function (r) {
      var pad = function (s) { return " " + fold(s).replace(/[^a-z0-9]+/g, " "); };
      r.ft = pad(r.t); r.fx = pad((r.x || "") + " " + (r.b || "") + " " + r.k); r.d = r.d || "";
    });
    run();
    box.addEventListener("input", run);
  }).catch(function () { note.textContent = "Search could not load. Please try again."; });
  form.addEventListener("submit", function (e) {
    e.preventDefault();
    if (rows) run();
    history.replaceState(null, "", "?q=" + encodeURIComponent(box.value.trim()));
  });
})();
