/*
  Portuphy Estates sign-up pop-up
  One self-contained script. Put this file in the site's public folder and load
  it on every page with a script tag: src="/portuphy-leads.js", with defer,
  placed just before the closing body tag.

  Set ENDPOINT below to the web app address of the Google Apps Script
  (see google-sheet-receiver.gs). With ENDPOINT left empty, the pop-up
  runs in preview mode: it shows the thank-you screen and sends nothing.
*/
(function () {
  var CONFIG = {
    ENDPOINT: "",                     // Google Apps Script web app URL
    WHATSAPP: "233555747276",         // digits only, used for the "Chat on WhatsApp" button
    PRIVACY_URL: "/privacy",          // privacy policy page on portuphyestates.com
    DELAY_MS: 20000,                  // open after 20 seconds ...
    SCROLL_SHARE: 0.5,                // ... or after half the page is scrolled ...
    EXIT_INTENT: true,                // ... or when the mouse heads for the tab bar (desktop)
    SNOOZE_DAYS: 7,                   // after a close, wait this long before showing again
    SKIP_PATHS: ["/contact"],         // pages where it never opens by itself
    GATE_BROCHURES: false,            // true: ask for details before a brochure opens
    AREAS: ["Airport", "Cantonments", "East Legon", "East Legon Hills", "Labone",
            "Osu", "Ridge", "Roman Ridge", "Tse Addo", "North Dzorwulu", "Dubai", "Not sure yet"],
    PREVIEW: false                    // true forces preview mode (nothing is sent)
  };
  if (window.PORTUPHY_LEADS) for (var k in window.PORTUPHY_LEADS) CONFIG[k] = window.PORTUPHY_LEADS[k];

  var KEY_DONE = "pe_lead_done", KEY_SNOOZE = "pe_lead_snooze", KEY_SESSION = "pe_lead_seen";
  function get(store, k) { try { return window[store].getItem(k); } catch (e) { return null; } }
  function set(store, k, v) { try { window[store].setItem(k, v); } catch (e) {} }

  var css = [
    ".pe-ov{position:fixed;inset:0;z-index:99999;background:rgba(12,10,8,.62);display:flex;align-items:center;justify-content:center;padding:16px;opacity:0;transition:opacity .25s}",
    ".pe-ov.pe-on{opacity:1}",
    ".pe-box{position:relative;width:100%;max-width:460px;max-height:calc(100vh - 32px);overflow:auto;background:#fff;color:#1a1714;border-radius:14px;box-shadow:0 24px 70px rgba(0,0,0,.35);font:16px/1.5 Lato,'Helvetica Neue',Arial,sans-serif;transform:translateY(16px);transition:transform .25s}",
    ".pe-on .pe-box{transform:none}",
    ".pe-top{background:#141210;color:#f4ece3;padding:26px 28px 22px;border-bottom:3px solid #b87333}",
    ".pe-brand{font:600 12px/1 Lato,Arial,sans-serif;letter-spacing:.14em;color:#d39a63;margin:0 0 10px}",
    ".pe-top h2{font:700 27px/1.15 'Playfair Display',Georgia,serif;margin:0 0 8px;color:#fff}",
    ".pe-top p{margin:0;color:#d9cfc4;font-size:15px}",
    ".pe-x{position:absolute;top:10px;right:10px;width:40px;height:40px;border:0;border-radius:50%;background:transparent;color:#f4ece3;font-size:26px;line-height:40px;cursor:pointer}",
    ".pe-x:hover,.pe-x:focus-visible{background:rgba(255,255,255,.12);outline:none}",
    ".pe-form{padding:22px 28px 24px;display:grid;gap:12px}",
    ".pe-form label{display:grid;gap:4px;font-size:13px;font-weight:700;color:#4a423b}",
    ".pe-form input,.pe-form select{font:16px Lato,Arial,sans-serif;padding:11px 12px;border:1px solid #d6cdc4;border-radius:8px;background:#fff;color:#1a1714;width:100%}",
    ".pe-form input:focus,.pe-form select:focus{outline:2px solid #b87333;outline-offset:1px;border-color:#b87333}",
    ".pe-row{display:grid;grid-template-columns:1fr 1fr;gap:12px}",
    ".pe-ok{display:flex!important;grid-template-columns:none;gap:10px;align-items:flex-start;font-weight:400!important;font-size:13px!important;color:#5c534b!important}",
    ".pe-ok input{width:18px;height:18px;margin:2px 0 0;flex:none;accent-color:#b87333}",
    ".pe-ok a{color:#9a5c26}",
    ".pe-btn{font:700 16px Lato,Arial,sans-serif;padding:14px;border:0;border-radius:8px;background:#b87333;color:#fff;cursor:pointer;min-height:48px}",
    ".pe-btn:hover{background:#9f612a}.pe-btn:disabled{opacity:.6;cursor:wait}",
    ".pe-err{color:#b3261e;font-size:13px;min-height:1em;margin:0}",
    ".pe-hp{position:absolute!important;left:-9999px!important;height:0;overflow:hidden}",
    ".pe-thanks{padding:26px 28px 28px;text-align:center;display:grid;gap:14px}",
    ".pe-thanks p{margin:0;color:#4a423b}",
    ".pe-wa{display:inline-block;text-decoration:none;font:700 16px Lato,Arial,sans-serif;padding:13px 18px;border-radius:8px;background:#1f8f4e;color:#fff}",
    ".pe-tab{position:fixed;z-index:99998;left:16px;bottom:16px;border:0;border-radius:999px;background:#141210;color:#f4ece3;font:700 14px Lato,Arial,sans-serif;padding:12px 18px;box-shadow:0 8px 24px rgba(0,0,0,.25);cursor:pointer;border:1px solid #b87333}",
    "@media(max-width:520px){.pe-ov{align-items:flex-end;padding:0}.pe-box{max-width:none;border-radius:16px 16px 0 0;max-height:92vh}.pe-row{grid-template-columns:1fr}.pe-top{padding:22px 20px 18px}.pe-form,.pe-thanks{padding:18px 20px 22px}.pe-top h2{font-size:24px}}",
    "@media(prefers-reduced-motion:reduce){.pe-ov,.pe-box{transition:none}}"
  ].join("");

  function esc(s) { return String(s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); }

  var ov, lastFocus, pendingBrochure = null, tab;
  var listing = "";
  function findListing() {
    if (CONFIG.LISTING !== undefined) return CONFIG.LISTING;
    var id = new URLSearchParams(location.search).get("id");
    if (!id) return "";
    var h = document.querySelector("main h2");
    var t = h && h.textContent.trim();
    return t && t.length < 60 ? t : id.replace(/-/g, " ").replace(/\b\w/g, function (c) { return c.toUpperCase(); });
  }

  function build(heading, sub) {
    var areas = CONFIG.AREAS.map(function (a) { return "<option>" + esc(a) + "</option>"; }).join("");
    ov = document.createElement("div");
    ov.className = "pe-ov";
    ov.innerHTML =
      '<div class="pe-box" role="dialog" aria-modal="true" aria-labelledby="pe-h">' +
        '<div class="pe-top"><button class="pe-x" type="button" aria-label="Close">&times;</button>' +
          '<p class="pe-brand">PORTUPHY ESTATES</p><h2 id="pe-h">' + esc(heading) + '</h2><p>' + esc(sub) + '</p></div>' +
        '<form class="pe-form" novalidate>' +
          '<label>Full name<input name="name" id="pe-name" autocomplete="name" required></label>' +
          '<div class="pe-row">' +
            '<label>Email<input name="email" id="pe-email" type="email" autocomplete="email" required></label>' +
            '<label>WhatsApp or phone<input name="phone" id="pe-phone" type="tel" autocomplete="tel" placeholder="+233 55 000 0000" required></label>' +
          '</div>' +
          '<div class="pe-row">' +
            '<label>I want to<select name="goal" id="pe-goal"><option>Buy a home to live in</option><option>Invest for rental income</option><option>Both</option><option>Just exploring</option></select></label>' +
            '<label>Area of interest<select name="area" id="pe-area">' + areas + '</select></label>' +
          '</div>' +
          '<input class="pe-hp" name="company" id="pe-company" tabindex="-1" autocomplete="off" aria-hidden="true">' +
          '<label class="pe-ok"><input type="checkbox" name="consent" id="pe-consent" required><span>Portuphy Estates may contact me by email, phone or WhatsApp about properties. I can opt out at any time. <a href="' + esc(CONFIG.PRIVACY_URL) + '" target="_blank" rel="noopener">Privacy policy</a></span></label>' +
          '<p class="pe-err" role="alert"></p>' +
          '<button class="pe-btn" type="submit">Send me the listings</button>' +
        '</form>' +
      '</div>';
    document.body.appendChild(ov);
    ov.querySelector(".pe-x").onclick = function () { close(true); };
    ov.addEventListener("mousedown", function (e) { if (e.target === ov) close(true); });
    ov.addEventListener("keydown", trap);
    ov.querySelector("form").addEventListener("submit", submit);
  }

  function trap(e) {
    if (e.key === "Escape") { close(true); return; }
    if (e.key !== "Tab") return;
    var f = ov.querySelectorAll("button,input:not(.pe-hp),select,a[href]");
    var first = f[0], last = f[f.length - 1];
    if (e.shiftKey && document.activeElement === first) { last.focus(); e.preventDefault(); }
    else if (!e.shiftKey && document.activeElement === last) { first.focus(); e.preventDefault(); }
  }

  function open(reason) {
    if (ov) return;
    var heading = "Get new off-plan launches first";
    var sub = "Price lists, payment plans and early-access units in Accra, sent to your inbox or WhatsApp.";
    if (reason === "brochure") { heading = "Get the full brochure"; sub = "Tell us where to reach you and the brochure opens straight away. We'll send the latest price list too."; }
    listing = findListing();
    if (reason !== "brochure" && listing) { heading = "Get the " + listing + " price list"; sub = "Unit prices, the payment plan and handover date, sent to your inbox or WhatsApp."; }
    lastFocus = document.activeElement;
    build(heading, sub);
    if (listing) { var a = ov.querySelector("#pe-area"); a.value = "Not sure yet"; }
    set("sessionStorage", KEY_SESSION, "1");
    requestAnimationFrame(function () { ov.classList.add("pe-on"); ov.querySelector("#pe-name").focus(); });
    if (tab) tab.hidden = true;
  }

  function close(snooze) {
    if (!ov) return;
    if (snooze) set("localStorage", KEY_SNOOZE, String(Date.now() + CONFIG.SNOOZE_DAYS * 864e5));
    ov.remove(); ov = null; pendingBrochure = null;
    if (lastFocus && lastFocus.focus) lastFocus.focus();
    showTab();
  }

  function submit(e) {
    e.preventDefault();
    var f = e.target, err = f.querySelector(".pe-err"), btn = f.querySelector(".pe-btn");
    function val(id) { return f.querySelector("#" + id).value.trim(); }
    var consent = f.querySelector("#pe-consent").checked;
    var d = {
      name: val("pe-name"), email: val("pe-email"), phone: val("pe-phone"),
      goal: val("pe-goal"), area: val("pe-area"), consent: consent ? "yes" : "no",
      company: val("pe-company"), page: location.pathname + location.search, listing: listing,
      referrer: document.referrer, utm: (location.search.match(/utm_[a-z]+=[^&]*/g) || []).join("&"),
      message: "", source: pendingBrochure ? "Brochure" : "Pop-up"
    };
    if (d.name.length < 2) return fail("Please enter your name.", "pe-name");
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(d.email)) return fail("Please enter a valid email address.", "pe-email");
    if (d.phone.replace(/\D/g, "").length < 9) return fail("Please enter your number with its country code, for example +233.", "pe-phone");
    if (!consent) return fail("Please tick the box so we can contact you.", "pe-consent");
    if (d.company) return thanks(d); // a bot filled the hidden field: pretend success, send nothing
    btn.disabled = true; btn.textContent = "Sending...";
    if (!CONFIG.ENDPOINT || CONFIG.PREVIEW) return setTimeout(function () { thanks(d); }, 500);
    var body = new URLSearchParams(d).toString();
    fetch(CONFIG.ENDPOINT, { method: "POST", mode: "no-cors", headers: { "Content-Type": "application/x-www-form-urlencoded" }, body: body })
      .then(function () { thanks(d); })
      .catch(function () { btn.disabled = false; btn.textContent = "Send me the listings"; err.textContent = "That didn't go through. Please try again, or message us on WhatsApp."; });
    function fail(msg, id) { err.textContent = msg; var el = f.querySelector("#" + id); if (el) el.focus(); }
  }

  function thanks(d) {
    set("localStorage", KEY_DONE, "1");
    var first = d.name.split(" ")[0];
    var msg = "Hi Portuphy Estates, I'm " + d.name + ". I'm interested in " + (d.listing || d.area) + ".";
    var box = ov.querySelector(".pe-box");
    box.querySelector("form").remove();
    var t = document.createElement("div");
    t.className = "pe-thanks";
    t.innerHTML = "<p><strong>Thank you, " + esc(first) + ".</strong></p><p>We'll be in touch soon with listings that match. For a faster answer, message us on WhatsApp.</p>" +
      '<p><a class="pe-wa" target="_blank" rel="noopener" href="https://wa.me/' + esc(CONFIG.WHATSAPP) + "?text=" + encodeURIComponent(msg) + '">Chat on WhatsApp</a></p>';
    box.appendChild(t);
    box.querySelector("#pe-h").textContent = "You're on the list";
    if (pendingBrochure) {
      var b = document.createElement("p");
      b.innerHTML = '<a class="pe-btn" style="display:inline-block;text-decoration:none" target="_blank" rel="noopener" href="' + esc(pendingBrochure) + '">Open the brochure</a>';
      t.insertBefore(b, t.lastChild);
    }
    if (tab) tab.remove();
  }

  function showTab() {
    if (get("localStorage", KEY_DONE)) return;
    if (!tab) {
      tab = document.createElement("button");
      tab.type = "button"; tab.className = "pe-tab"; tab.textContent = "Get price lists";
      tab.onclick = function () { open("tab"); };
      document.body.appendChild(tab);
    }
    tab.hidden = false;
  }

  function canAutoOpen() {
    if (get("localStorage", KEY_DONE)) return false;
    if (get("sessionStorage", KEY_SESSION)) return false;
    if (Number(get("localStorage", KEY_SNOOZE) || 0) > Date.now()) return false;
    return CONFIG.SKIP_PATHS.indexOf(location.pathname.replace(/\/$/, "") || "/") === -1;
  }

  function init() {
    var s = document.createElement("style"); s.textContent = css; document.head.appendChild(s);
    if (get("sessionStorage", KEY_SESSION) || Number(get("localStorage", KEY_SNOOZE) || 0) > Date.now()) showTab();
    if (CONFIG.GATE_BROCHURES) {
      document.addEventListener("click", function (e) {
        var a = e.target.closest && e.target.closest('a[href*="/brochures/"]');
        if (!a || get("localStorage", KEY_DONE)) return;
        e.preventDefault(); pendingBrochure = a.href; open("brochure");
      }, true);
    }
    if (!canAutoOpen()) return;
    var fired = false;
    function fire() { if (fired || !canAutoOpen()) return; fired = true; open("auto"); }
    setTimeout(fire, CONFIG.DELAY_MS);
    window.addEventListener("scroll", function () {
      var h = document.documentElement.scrollHeight - innerHeight;
      if (h > 0 && scrollY / h >= CONFIG.SCROLL_SHARE) fire();
    }, { passive: true });
    if (CONFIG.EXIT_INTENT && matchMedia("(pointer:fine)").matches) {
      document.addEventListener("mouseout", function (e) { if (!e.relatedTarget && e.clientY <= 0) fire(); });
    }
  }

  window.PortuphyLeads = { config: CONFIG, open: open, close: close, reset: function () { try { localStorage.removeItem(KEY_DONE); localStorage.removeItem(KEY_SNOOZE); sessionStorage.removeItem(KEY_SESSION); } catch (e) {} if (tab) { tab.remove(); tab = null; } } };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
})();
