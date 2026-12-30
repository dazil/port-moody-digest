(function () {
  var filter = document.getElementById("local-filter"), box = filter.querySelector("input");
  filter.hidden = false;
  function apply() {
    document.querySelectorAll("ul.events").forEach(function (list) {
      var shown = 0;
      list.querySelectorAll("li").forEach(function (li) {
        li.hidden = box.checked && li.classList.contains("nearby");
        if (!li.hidden) shown++;
      });
      list.hidden = list.previousElementSibling.hidden = !shown;
    });
  }
  box.checked = location.hash === "#port-moody";
  box.addEventListener("change", function () {
    history.replaceState(null, "", box.checked ? "#port-moody" : location.pathname);
    apply();
  });
  apply();
})();
