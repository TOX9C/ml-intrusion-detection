// Glossary search: hide the table rows that don't contain the typed word.
var filter = document.querySelector(".filter");
if (filter) filter.addEventListener("input", function () {
  var q = filter.value.trim().toLowerCase();
  document.querySelectorAll("tbody tr").forEach(function (tr) {
    tr.hidden = q !== "" && tr.textContent.toLowerCase().indexOf(q) === -1;
  });
});
