/* andyaltahawigrant.com. The press does not move; this only hands the form off. */
(function () {
  "use strict";
  // Broadside fits its wood type to the measure. A fit measured while the
  // fallback face is still painting comes out far too small, so never fit
  // until Six Caps itself is present; until then the cqi fallback in the CSS
  // holds the size.
  var fits = document.querySelectorAll(".fit");
  if (fits.length && document.fonts) {
    var ready = function () {
      try { return document.fonts.check('1em "Six Caps"'); } catch (err) { return false; }
    };
    var refit = function () {
      if (!ready()) { return false; }
      for (var i = 0; i < fits.length; i++) {
        var el = fits[i], box = el.parentElement.clientWidth;
        if (!box) { continue; }
        el.style.fontSize = "";
        var w = el.scrollWidth, cur = parseFloat(window.getComputedStyle(el).fontSize);
        if (w > 0 && cur > 0) { el.style.fontSize = (cur * box / w).toFixed(2) + "px"; }
      }
      return true;
    };
    try { document.fonts.load('1em "Six Caps"').then(refit); } catch (err) { /* older engines */ }
    document.fonts.ready.then(refit);
    window.addEventListener("load", refit);
    [100, 400, 1200].forEach(function (ms) { window.setTimeout(refit, ms); });
    var t; window.addEventListener("resize", function () {
      window.clearTimeout(t); t = window.setTimeout(refit, 150);
    }, { passive: true });
  }

  var form = document.getElementById("cform");
  if (!form) { return; }
  form.addEventListener("submit", function (e) {
    e.preventDefault();
    var d = new FormData(form), get = function (k) { return (d.get(k) || "").toString().trim(); };
    var name = (get("first") + " " + get("last")).trim();
    var body = ["Name: " + name, "Email: " + get("email"), "Phone: " + get("phone"),
                "Writing as: " + get("topic"), "", get("message")].join("\n");
    window.location.href = "mailto:info@directlylisted.com"
      + "?subject=" + encodeURIComponent("Andy Altahawi Grant enquiry from " + (name || "the website"))
      + "&body=" + encodeURIComponent(body);
  });
})();
