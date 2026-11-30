(function () {
  var root = document.documentElement;
  var mq = window.matchMedia("(prefers-color-scheme: dark)");

  function resolved() { var t = root.getAttribute("data-theme"); return t || (mq.matches ? "dark" : "light"); }

  var toastEl, toastTimer;
  function toast(msg) {
    if (!toastEl) { toastEl = document.createElement("div"); toastEl.className = "toast"; toastEl.setAttribute("role", "status"); document.body.appendChild(toastEl); }
    toastEl.textContent = msg; toastEl.classList.add("show");
    clearTimeout(toastTimer); toastTimer = setTimeout(function () { toastEl.classList.remove("show"); }, 1600);
  }
  function copy(text) {
    if (navigator.clipboard && window.isSecureContext) {
      return navigator.clipboard.writeText(text).then(function () { toast("Copied"); }, function () { toast("Couldn't copy"); });
    }
    var ta = document.createElement("textarea"); ta.value = text; ta.setAttribute("readonly", ""); ta.style.position = "fixed"; ta.style.opacity = "0";
    document.body.appendChild(ta); ta.select();
    try { document.execCommand("copy"); toast("Copied"); } catch (e) { toast("Couldn't copy"); }
    document.body.removeChild(ta);
  }

  document.addEventListener("click", function (e) {
    var t = e.target.closest ? e.target : e.target.parentElement;
    var btn;

    if ((btn = t.closest(".theme-toggle"))) {
      var next = resolved() === "dark" ? "light" : "dark";
      var system = mq.matches ? "dark" : "light";
      // Picking the system theme goes back to following the system; picking the
      // other one is remembered as an override.
      try {
        if (next === system) localStorage.removeItem("theme");
        else localStorage.setItem("theme", next);
      } catch (err) {}
      if (next === system) root.removeAttribute("data-theme");
      else root.setAttribute("data-theme", next);
      return;
    }

    if ((btn = t.closest(".share"))) {
      var url = btn.getAttribute("data-url"), title = btn.getAttribute("data-title");
      if (navigator.share) { navigator.share({ title: title, url: url }).catch(function () {}); }
      else { copy(url); }
      return;
    }

    if ((btn = t.closest("[data-filter]"))) {
      var f = btn.getAttribute("data-filter");
      document.querySelectorAll("[data-filter]").forEach(function (b) { b.setAttribute("aria-pressed", String(b === btn)); });
      var shown = 0;
      document.querySelectorAll(".feed .entry").forEach(function (el) {
        el.hidden = f !== "all" && el.getAttribute("data-type") !== f;
        if (!el.hidden) shown++;
      });
      var empty = document.querySelector(".feed-empty");
      if (empty) empty.hidden = shown > 0;
      return;
    }

    if ((btn = t.closest("[data-cite]"))) {
      var box = btn.closest(".cite"), key = btn.getAttribute("data-cite");
      box.querySelectorAll("[data-cite]").forEach(function (b) { b.setAttribute("aria-pressed", String(b === btn)); });
      box.querySelectorAll("[data-cite-panel]").forEach(function (p) { p.hidden = p.getAttribute("data-cite-panel") !== key; });
      return;
    }

    if ((btn = t.closest(".cite .copy"))) {
      var pre = btn.closest(".cite").querySelector(".cite-panel:not([hidden]) pre");
      if (pre) copy(pre.textContent);
    }
  });
})();
