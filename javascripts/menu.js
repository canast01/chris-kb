// On a phone, a page without pages below it opened the menu on an empty list.
// Go one step up, so the menu shows the pages next to it.
(function () {
  function stepUp() {
    document.querySelectorAll(".md-nav--primary .md-nav__item--active > .md-nav__toggle").forEach(function (box) {
      var nav = box.parentElement.querySelector(":scope > nav");
      if (box.checked && nav && !nav.querySelector("li")) box.checked = false;
    });
  }
  if (window.document$ && window.document$.subscribe) window.document$.subscribe(stepUp);
  else document.addEventListener("DOMContentLoaded", stepUp);
})();
