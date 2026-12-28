(function () {
  // Mobile menu
  var btn = document.querySelector(".menu-btn"), nav = document.getElementById("nav");
  if (btn && nav) btn.addEventListener("click", function () {
    var open = nav.classList.toggle("open");
    btn.setAttribute("aria-expanded", open ? "true" : "false");
  });

  // Buttons that open the sign-up form (pop-up), e.g. "Get the price list"
  document.addEventListener("click", function (e) {
    var t = e.target.closest && e.target.closest("[data-open-leads]");
    if (!t || !window.PortuphyLeads) return;
    e.preventDefault();
    if (t.getAttribute("data-listing") !== null) window.PortuphyLeads.config.LISTING = t.getAttribute("data-listing");
    window.PortuphyLeads.open("cta");
  });

  // Property filters
  var form = document.getElementById("filters");
  if (form) {
    var cards = Array.prototype.slice.call(document.querySelectorAll("[data-card]"));
    var count = document.getElementById("result-count"), empty = document.getElementById("no-results");
    function apply() {
      var area = form.area.value, price = form.price.value, beds = form.beds.value, type = form.type.value, shown = 0;
      cards.forEach(function (c) {
        var p = Number(c.dataset.price), bmin = Number(c.dataset.bmin), bmax = Number(c.dataset.bmax);
        var ok = (!area || c.dataset.area === area) && (!type || c.dataset.type === type);
        if (ok && price) { var r = price.split("-"); ok = p >= Number(r[0]) && (r[1] === "" || p < Number(r[1])); }
        if (ok && beds !== "") { var b = Number(beds); ok = b === 4 ? bmax >= 4 : (bmin <= b && bmax >= b); }
        c.hidden = !ok; if (ok) shown++;
      });
      count.textContent = shown === cards.length ? "Showing all " + shown + " properties" : "Showing " + shown + " of " + cards.length + " properties";
      empty.hidden = shown !== 0;
      var q = new URLSearchParams();
      ["area", "price", "beds", "type"].forEach(function (k) { if (form[k].value !== "") q.set(k, form[k].value); });
      history.replaceState(null, "", q.toString() ? "?" + q : location.pathname);
    }
    var params = new URLSearchParams(location.search);
    ["area", "price", "beds", "type"].forEach(function (k) { if (params.has(k)) form[k].value = params.get(k); });
    form.addEventListener("change", apply);
    form.addEventListener("reset", function () { setTimeout(apply, 0); });
    apply();
  }

  // Contact form: sends to the same Google Sheet as the pop-up
  var cf = document.getElementById("contact-form");
  if (cf) cf.addEventListener("submit", function (e) {
    e.preventDefault();
    var err = cf.querySelector(".err"), b = cf.querySelector("button[type=submit]");
    function v(n) { return (cf[n] && cf[n].value || "").trim(); }
    var d = { name: v("name"), email: v("email"), phone: v("phone"), goal: v("goal"), area: v("area"), listing: v("listing"),
      message: v("message"), consent: cf.consent.checked ? "yes" : "no", company: v("company"), page: location.pathname,
      referrer: document.referrer, utm: (location.search.match(/utm_[a-z]+=[^&]*/g) || []).join("&"), source: "Contact form" };
    function fail(m, n) { err.textContent = m; if (cf[n]) cf[n].focus(); }
    if (d.name.length < 2) return fail("Please enter your name.", "name");
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(d.email)) return fail("Please enter a valid email address.", "email");
    if (d.phone.replace(/\D/g, "").length < 9) return fail("Please enter your number with its country code, for example +233.", "phone");
    if (d.consent !== "yes") return fail("Please tick the box so we can contact you.", "consent");
    err.textContent = "";
    function done() {
      try { localStorage.setItem("pe_lead_done", "1"); } catch (x) {}
      var msg = "Hi Portuphy Estates, I'm " + d.name + ". I just sent an enquiry" + (d.listing ? " about " + d.listing : "") + ".";
      document.getElementById("done-wa").href = "https://wa.me/233555747276?text=" + encodeURIComponent(msg);
      cf.hidden = true; document.getElementById("form-done").classList.add("show");
    }
    if (d.company) return done();
    var cfg = (window.PortuphyLeads && window.PortuphyLeads.config) || {};
    b.disabled = true; b.textContent = "Sending...";
    if (!cfg.ENDPOINT || cfg.PREVIEW) return setTimeout(done, 500);
    fetch(cfg.ENDPOINT, { method: "POST", mode: "no-cors", headers: { "Content-Type": "application/x-www-form-urlencoded" }, body: new URLSearchParams(d).toString() })
      .then(done)
      .catch(function () { b.disabled = false; b.textContent = "Send enquiry"; err.textContent = "That didn't go through. Please try again, or message us on WhatsApp."; });
  });
})();
