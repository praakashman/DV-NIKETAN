/* DV Niketan School — site behaviours (progressive enhancement only) */
(function () {
  "use strict";

  // Close mobile menu after a link is clicked
  document.querySelectorAll("#mainNav .nav-link:not(.dropdown-toggle)").forEach(function (link) {
    link.addEventListener("click", function () {
      var nav = document.getElementById("mainNav");
      if (nav && nav.classList.contains("show")) {
        bootstrap.Collapse.getOrCreateInstance(nav).hide();
      }
    });
  });

  // Gallery lightbox (delegated)
  var lightbox = document.getElementById("lightbox");
  if (lightbox) {
    var lbImg = lightbox.querySelector("img");
    var lbCaption = lightbox.querySelector(".lb-caption");
    document.querySelectorAll("[data-lightbox]").forEach(function (thumb) {
      thumb.addEventListener("click", function (e) {
        e.preventDefault();
        var src = thumb.getAttribute("data-full") || (thumb.querySelector("img") || {}).src;
        if (!src) return;
        lbImg.src = src;
        lbImg.alt = thumb.getAttribute("data-caption") || "";
        lbCaption.textContent = thumb.getAttribute("data-caption") || "";
        lightbox.classList.add("open");
        lightbox.setAttribute("aria-hidden", "false");
        lightbox.querySelector(".lb-close").focus();
      });
    });
    function closeLb() {
      lightbox.classList.remove("open");
      lightbox.setAttribute("aria-hidden", "true");
      lbImg.src = "";
    }
    lightbox.querySelector(".lb-close").addEventListener("click", closeLb);
    lightbox.addEventListener("click", function (e) {
      if (e.target === lightbox) closeLb();
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && lightbox.classList.contains("open")) closeLb();
    });
  }

  // Simple client-side password match hint on login (dev mode)
  // Auto-dismiss alerts after 6s
  setTimeout(function () {
    document.querySelectorAll(".alert-dismissible").forEach(function (alertEl) {
      try { bootstrap.Alert.getOrCreateInstance(alertEl).close(); } catch (err) { /* noop */ }
    });
  }, 6000);
})();
