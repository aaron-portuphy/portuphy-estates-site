#!/usr/bin/env python3
"""Builds the Portuphy Estates website into ./public as plain, pre-rendered HTML.

Usage:  SITE_URL=https://portuphyestates.com python3 build.py
SITE_URL decides canonical links, social preview images and the sitemap.
Any SITE_URL other than portuphyestates.com builds a preview: a banner shows,
and search engines are told not to index it.
"""
import json, os, shutil, html, datetime
from urllib.parse import quote

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "public")
SITE_URL = os.environ.get("SITE_URL", "https://portuphyestates.com").rstrip("/")
LIVE = SITE_URL in ("https://portuphyestates.com", "https://www.portuphyestates.com")
BROCHURE_BASE = os.environ.get("BROCHURE_BASE", "https://portuphyestates.com/brochures/")
LEADS_ENDPOINT = os.environ.get("LEADS_ENDPOINT", "")  # Google Apps Script /exec URL; empty = preview mode
PHONE_DISPLAY, PHONE = "+233 555 747 276", "+233555747276"
WA = "233555747276"
EMAIL = "info@portuphyestates.com"
TODAY = datetime.date.today().isoformat()
COMMUNITIES = ["Labone", "Osu", "Airport", "East Legon", "East Legon Hills", "Tse Addo", "Roman Ridge", "Ridge", "Cantonments"]
SOCIAL = [
    ("Facebook", "https://web.facebook.com/profile.php?id=61583312503299",
     '<path d="M14 8V6.3c0-.8.2-1.3 1.4-1.3H17V2h-2.6C11.3 2 10 3.6 10 6.1V8H8v3h2v11h4V11h2.7l.3-3z"/>'),
    ("Instagram", "https://www.instagram.com/portuphy_estates/",
     '<path d="M12 7a5 5 0 1 0 0 10 5 5 0 0 0 0-10zm0 8.2A3.2 3.2 0 1 1 12 8.8a3.2 3.2 0 0 1 0 6.4zM17.3 5.4a1.2 1.2 0 1 0 0 2.4 1.2 1.2 0 0 0 0-2.4zM21.9 7c-.1-1.6-.4-3-1.6-4.2S17.6 1.2 16 1.1C14.4 1 9.6 1 8 1.1 6.4 1.2 5 1.5 3.8 2.7S2.2 5.4 2.1 7C2 8.6 2 13.4 2.1 15c.1 1.6.4 3 1.6 4.2s2.6 1.5 4.2 1.6c1.6.1 6.4.1 8 0 1.6-.1 3-.4 4.2-1.6s1.5-2.6 1.6-4.2c.1-1.6.1-6.4 0-8zm-2.1 9.7a3.3 3.3 0 0 1-1.8 1.8c-1.3.5-4.3.4-5.7.4s-4.4.1-5.7-.4a3.3 3.3 0 0 1-1.8-1.8c-.5-1.3-.4-4.3-.4-5.7s-.1-4.4.4-5.7A3.3 3.3 0 0 1 6.6 3.5C7.9 3 10.9 3.1 12.3 3.1s4.4-.1 5.7.4a3.3 3.3 0 0 1 1.8 1.8c.5 1.3.4 4.3.4 5.7s.1 4.4-.4 5.7z"/>'),
    ("LinkedIn", "https://www.linkedin.com/company/109440270/",
     '<path d="M4.98 3.5a2.5 2.5 0 1 1 0 5 2.5 2.5 0 0 1 0-5zM3 9.5h4V21H3zM9.5 9.5h3.8v1.6h.1c.5-1 1.8-2 3.8-2 4 0 4.8 2.6 4.8 6.1V21h-4v-5.1c0-1.2 0-2.8-1.7-2.8s-2 1.3-2 2.7V21h-4z"/>'),
]
WA_ICON = '<svg viewBox="0 0 32 32" aria-hidden="true"><path d="M16 3C9 3 3.3 8.6 3.3 15.6c0 2.2.6 4.4 1.7 6.3L3.2 29l7.3-1.9a12.7 12.7 0 0 0 5.5 1.3c7 0 12.7-5.7 12.7-12.7S23 3 16 3zm0 23.2c-1.9 0-3.8-.5-5.4-1.5l-.4-.2-4.3 1.1 1.2-4.2-.3-.4a10.5 10.5 0 1 1 9.2 5.2zm5.8-7.9c-.3-.2-1.9-.9-2.2-1s-.5-.2-.7.2-.8 1-1 1.2-.4.2-.7.1a8.6 8.6 0 0 1-4.3-3.7c-.3-.6.3-.5.9-1.7.1-.2 0-.4 0-.5l-1-2.4c-.3-.6-.5-.5-.7-.5h-.6a1.2 1.2 0 0 0-.9.4 3.7 3.7 0 0 0-1.2 2.8 6.5 6.5 0 0 0 1.4 3.4 14.8 14.8 0 0 0 5.7 5c2.1.9 2.9 1 4 .8.6-.1 1.9-.8 2.2-1.5s.3-1.4.2-1.5-.3-.2-.6-.4z"/></svg>'

e = lambda s: html.escape(str(s), quote=True)
L = json.load(open(os.path.join(ROOT, "data", "listings.json")))


def money(n):
    return "${:,.0f}".format(n)


def price_text(x):
    return f"{money(x['price_from'])} to {money(x['price_to'])}" if x.get("price_to") else f"From {money(x['price_from'])}"


def beds_text(x):
    lo, hi = x["bed_min"], x["bed_max"]
    word = lambda n: "Studio" if n == 0 else f"{n} bed"
    return word(lo) if lo == hi else f"{word(lo)} to {hi} bed"


def where(x):
    return f"{x['area']}, Accra" if x.get("area") else "Accra"


def wa_link(text):
    return f"https://wa.me/{WA}?text={quote(text)}"


def url(path):
    return SITE_URL + path


def page(path, title, desc, body, *, current="", og_image="/img/og-home.jpg", listing="", jsonld=None, extra_head=""):
    robots = "index,follow" if LIVE else "noindex,nofollow"
    wa_text = f"Hi Portuphy Estates, I'm interested in {listing}." if listing else "Hi Portuphy Estates, I'd like to know more about your properties."
    nav = [("/", "Home"), ("/properties/", "Properties"), ("/about/", "About"), ("/contact/", "Contact")]
    nav_html = "".join(f'<a href="{h}"{" aria-current=\"page\"" if current == h else ""}>{t}</a>' for h, t in nav)
    ld = "".join(f'<script type="application/ld+json">{json.dumps(j, ensure_ascii=False)}</script>' for j in (jsonld or []))
    social = "".join(f'<a href="{u}" rel="noopener" target="_blank" aria-label="Portuphy Estates on {n}"><svg viewBox="0 0 24 24" aria-hidden="true">{p}</svg></a>' for n, u, p in SOCIAL)
    preview = "" if LIVE else '<div class="preview-bar"><b>Preview</b> of the new portuphyestates.com. Forms here send nothing yet.</div>'
    leads_cfg = {"LISTING": listing, "GATE_BROCHURES": True, "ENDPOINT": LEADS_ENDPOINT}
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{e(url(path))}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Portuphy Estates">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{e(url(path))}">
<meta property="og:image" content="{e(url(og_image))}">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#141210">
<link rel="icon" type="image/png" href="/img/favicon.png">
<link rel="apple-touch-icon" href="/img/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Lato:wght@400;700&family=Playfair+Display:wght@700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/css/site.css?v={TODAY}">
{extra_head}{ld}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
{preview}
<header class="site-header">
  <div class="wrap">
    <a class="brand" href="/" aria-label="Portuphy Estates home"><img src="/img/logo-light.png" alt="Portuphy Estates" width="123" height="46"></a>
    <button class="menu-btn" type="button" aria-controls="nav" aria-expanded="false" aria-label="Menu"><span></span></button>
    <nav class="nav" id="nav" aria-label="Main">{nav_html}<a class="btn btn-copper" href="/contact/#enquire" data-open-leads data-listing="{e(listing)}">Get price lists</a></nav>
  </div>
</header>
<main id="main">
{body}
</main>
<footer class="site-footer">
  <div class="wrap">
    <div class="foot-grid">
      <div>
        <a class="brand" href="/"><img src="/img/logo-light.png" alt="Portuphy Estates" width="139" height="52"></a>
        <p>Vetted off-plan homes in Accra's best neighbourhoods, with clear pricing and support for buyers at home and abroad.</p>
        <div class="social">{social}</div>
      </div>
      <div><h2>Explore</h2><ul><li><a href="/properties/">All properties</a></li><li><a href="/properties/?type=Apartments">Apartments</a></li><li><a href="/properties/?type=Houses">Houses</a></li><li><a href="/properties/?type=Townhouses">Townhouses</a></li></ul></div>
      <div><h2>Company</h2><ul><li><a href="/about/">About us</a></li><li><a href="/partners/">Developer partners</a></li><li><a href="/contact/">Contact</a></li><li><a href="/privacy/">Privacy policy</a></li><li><a href="/terms/">Terms of use</a></li></ul></div>
      <div><h2>Talk to us</h2><ul><li><a href="tel:{PHONE}">{PHONE_DISPLAY}</a></li><li><a href="{e(wa_link(wa_text))}" target="_blank" rel="noopener">WhatsApp us</a></li><li><a href="mailto:{EMAIL}">{EMAIL}</a></li><li>Accra, Ghana</li></ul></div>
    </div>
    <div class="foot-bottom"><span>&copy; 2026 Portuphy Estates. All rights reserved.</span><span>Crafted by Arthari Technologies Ltd</span></div>
  </div>
</footer>
<a class="wa-float" href="{e(wa_link(wa_text))}" target="_blank" rel="noopener" aria-label="Chat with Portuphy Estates on WhatsApp">{WA_ICON}<span>WhatsApp us</span></a>
<script>window.PORTUPHY_LEADS={json.dumps(leads_cfg)};</script>
<script src="/js/portuphy-leads.js?v={TODAY}" defer></script>
<script src="/js/site.js?v={TODAY}" defer></script>
</body>
</html>
"""


def card(x, heading="h3"):
    return f"""<article class="card" data-card data-area="{e(x.get('area') or 'Other')}" data-type="{e(x['type'])}" data-price="{x['price_from']}" data-bmin="{x['bed_min']}" data-bmax="{x['bed_max']}">
  <div class="card-media"><img src="/img/{x['slug']}-card.webp" alt="{e(x['name'])}, {e(where(x))}" width="720" height="540" loading="lazy" decoding="async"><span class="tag">{e(x['type'])}</span></div>
  <div class="card-body">
    <div class="card-loc">{e(where(x))}</div>
    <{heading}><a href="/properties/{x['slug']}/">{e(x['name'])}</a></{heading}>
    <p>{e(x['summary'])}</p>
    <div class="card-meta"><span class="price">{e(price_text(x))}</span><span class="beds">{e(beds_text(x))}</span></div>
  </div>
</article>"""


def cta_band(listing=""):
    msg = f"Hi Portuphy Estates, I'm interested in {listing}." if listing else "Hi Portuphy Estates, I'd like to talk about buying in Accra."
    return f"""<section class="cta-band"><div class="wrap">
  <div><h2>Ready to talk about your next property?</h2><p>Tell us what you're looking for and we'll send prices, payment plans and our honest view.</p></div>
  <div class="actions"><a class="btn btn-copper" href="/contact/#enquire">Send an enquiry</a><a class="btn btn-wa" href="{e(wa_link(msg))}" target="_blank" rel="noopener">{WA_ICON}WhatsApp us</a><a class="btn btn-ghost on-dark" href="tel:{PHONE}">Call {PHONE_DISPLAY}</a></div>
</div></section>"""


ORG = {
    "@context": "https://schema.org", "@type": "RealEstateAgent", "name": "Portuphy Estates",
    "url": SITE_URL + "/", "logo": SITE_URL + "/img/logo-dark.png", "image": SITE_URL + "/img/og-home.jpg",
    "telephone": PHONE, "email": EMAIL,
    "address": {"@type": "PostalAddress", "addressLocality": "Accra", "addressCountry": "GH"},
    "areaServed": [{"@type": "Place", "name": c + ", Accra"} for c in COMMUNITIES],
    "sameAs": [u for _, u, _ in SOCIAL],
}


def write(path, content):
    p = os.path.join(OUT, path.strip("/"), "index.html") if not path.endswith(".html") and not path.endswith(".xml") and not path.endswith(".txt") else os.path.join(OUT, path.strip("/"))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8").write(content)


def build():
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    shutil.copytree(os.path.join(ROOT, "static"), OUT)
    # social preview for home and other pages
    shutil.copy(os.path.join(OUT, "img", "deiterra-og.jpg"), os.path.join(OUT, "img", "og-home.jpg"))
    js = os.path.join(OUT, "js", "portuphy-leads.js")

    featured = [x for x in L if x["slug"] in ("le-ciel", "deiterra", "anabas", "belmonte", "sylvana-tower", "tower-residence")]
    areas_known = sorted({x["area"] for x in L if x.get("area")})

    # ---------- Home ----------
    home = f"""
<section class="hero">
  <div class="hero-media"><img src="/img/deiterra.webp" alt="" width="944" height="1208" fetchpriority="high"></div>
  <div class="wrap">
    <span class="eyebrow on-dark">Portuphy Estates · Accra</span>
    <h1>Vetted off-plan homes in Accra's best neighbourhoods</h1>
    <p class="lead">Buy with confidence from anywhere. We check every project's location, developer and delivery plan, then guide you through pricing, payment plans and paperwork.</p>
    <div class="hero-ctas">
      <a class="btn btn-copper" href="/properties/">See all {len(L)} properties</a>
      <a class="btn btn-wa" href="{e(wa_link("Hi Portuphy Estates, I'd like to talk about buying in Accra."))}" target="_blank" rel="noopener">{WA_ICON}WhatsApp us</a>
    </div>
    <ul class="hero-points"><li>Homes from $65,800</li><li>Developer payment plans</li><li>Support for diaspora buyers</li></ul>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <div class="section-head"><div><span class="eyebrow">Featured projects</span><h2>Homes our clients are asking about</h2></div><a class="btn btn-ghost" href="/properties/">View all properties</a></div>
    <div class="grid">{''.join(card(x) for x in featured)}</div>
  </div>
</section>

<section class="section dark">
  <div class="wrap">
    <span class="eyebrow">What we do</span>
    <h2 style="color:#fff">From first question to handover</h2>
    <p class="lead">Explore off-plan opportunities with verified project details, practical guidance and transparent pricing at every step.</p>
    <div class="features" style="margin-top:34px">
      <div class="feature"><span class="num">01</span><h3>Curated off-plan listings</h3><p>Vetted apartments, townhouses and houses across Accra, in one place.</p></div>
      <div class="feature"><span class="num">02</span><h3>Flexible payment plans</h3><p>Compare developer payment structures, deposits and handover timelines before you commit.</p></div>
      <div class="feature"><span class="num">03</span><h3>Diaspora buyer support</h3><p>Virtual viewings, due diligence and paperwork support for buyers living abroad.</p></div>
      <div class="feature"><span class="num">04</span><h3>High-growth locations</h3><p>Prime areas with strong rental demand and long-term upside.</p></div>
      <div class="feature"><span class="num">05</span><h3>Property management</h3><p>Oversight and maintenance to protect and grow your investment after handover.</p></div>
      <div class="feature"><span class="num">06</span><h3>Investment advice</h3><p>Data-driven insight and personal guidance for the off-plan market.</p></div>
    </div>
  </div>
</section>

<section class="section cream">
  <div class="wrap split">
    <div>
      <span class="eyebrow">Local knowledge</span>
      <h2>An agent who knows your neighbourhood</h2>
      <p class="lead">Each of our agents specialises in one community, so the person you speak to knows its streets, prices and developers.</p>
      <ul class="chips" style="margin-top:22px">{''.join(f'<li>{c}</li>' for c in COMMUNITIES)}</ul>
    </div>
    <div>
      <ol class="steps">
        <li><h3>Tell us your goal</h3><p>A home to live in, rental income, or both, and your budget.</p></li>
        <li><h3>Get a shortlist</h3><p>Price lists, payment plans and brochures for projects that fit.</p></li>
        <li><h3>View and decide</h3><p>In person or by video call, with our honest view of each option.</p></li>
        <li><h3>Buy with support</h3><p>Due diligence, contracts and payments, step by step.</p></li>
      </ol>
    </div>
  </div>
</section>

<section class="section">
  <div class="wrap split">
    <img src="/img/tower-int-2.webp" alt="Bedroom with floor-to-ceiling windows at Tower Residence" width="740" height="552" loading="lazy">
    <div>
      <span class="eyebrow">About Portuphy Estates</span>
      <h2>Let's find the right investment for you</h2>
      <p>Every project we offer is reviewed for location quality, developer track record and realistic delivery timelines. We give tailored support for remote buying, due diligence, payment planning and documentation.</p>
      <p>We put clear contracts, transparent processes and trusted partners first, to protect your investment.</p>
      <a class="btn btn-ghost" href="/about/">More about us</a>
    </div>
  </div>
</section>
{cta_band()}
"""
    write("/", page("/", "Portuphy Estates | Vetted off-plan homes in Accra",
                    f"Off-plan apartments, townhouses and houses in Labone, East Legon, Airport West and more, from $65,800. Vetted projects, payment plans and diaspora buyer support. Call or WhatsApp {PHONE_DISPLAY}.",
                    home, current="/", jsonld=[ORG]))

    # ---------- Properties ----------
    opts = lambda vals: "".join(f'<option value="{e(v)}">{e(t)}</option>' for v, t in vals)
    area_opts = [("", "Any area")] + [(a, a) for a in areas_known] + [("Other", "Other Accra areas")]
    listing_page = f"""
<section class="page-head"><div class="wrap">
  <nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a><span>/</span>Properties</nav>
  <h1>Off-plan properties in Accra</h1>
  <p class="lead">{len(L)} vetted projects, from studios to five-bedroom homes. Filter by area, price and bedrooms.</p>
</div></section>
<section class="section tight"><div class="wrap">
  <form class="filters" id="filters" aria-label="Filter properties">
    <label>Area<select name="area">{opts(area_opts)}</select></label>
    <label>Price<select name="price">{opts([("", "Any price"), ("0-100000", "Under $100,000"), ("100000-250000", "$100,000 to $250,000"), ("250000-500000", "$250,000 to $500,000"), ("500000-", "$500,000 and up")])}</select></label>
    <label>Bedrooms<select name="beds">{opts([("", "Any"), ("0", "Studio"), ("1", "1 bed"), ("2", "2 bed"), ("3", "3 bed"), ("4", "4 bed or more")])}</select></label>
    <label>Type<select name="type">{opts([("", "Any type"), ("Apartments", "Apartments"), ("Townhouses", "Townhouses"), ("Houses", "Houses")])}</select></label>
    <button class="btn btn-ghost" type="reset">Clear</button>
  </form>
  <p class="result-count" id="result-count" aria-live="polite">Showing all {len(L)} properties</p>
  <div class="grid">{''.join(card(x, 'h2') for x in L)}</div>
  <div class="empty" id="no-results" hidden><p><strong>Nothing matches those filters yet.</strong></p><p>Tell us what you're after and we'll look across our developer partners for you.</p><a class="btn btn-copper" href="/contact/#enquire">Ask us</a></div>
</div></section>
{cta_band()}
"""
    itemlist = {"@context": "https://schema.org", "@type": "ItemList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "url": url(f"/properties/{x['slug']}/"), "name": x["name"]} for i, x in enumerate(L)]}
    write("/properties/", page("/properties/", "Off-plan apartments and homes for sale in Accra | Portuphy Estates",
                               f"Browse {len(L)} vetted off-plan projects in Accra, from {money(min(x['price_from'] for x in L))}. Filter by area, price and bedrooms, and get price lists and payment plans.",
                               listing_page, current="/properties/", jsonld=[itemlist]))

    # ---------- Listing pages ----------
    for x in L:
        name = x["name"]
        facts = [("Price", price_text(x)), ("Bedrooms", beds_text(x)), ("Type", x["type"]), ("Location", x.get("area_note") or where(x))]
        for k, v in x["facts"]:
            if k not in ("Unit types",):
                facts.append((k, v))
        facts_html = "".join(f"<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>" for k, v in facts)
        brochure = ""
        if x.get("brochure"):
            brochure = f'<a class="btn btn-ghost" href="{e(BROCHURE_BASE + x["brochure"])}" target="_blank" rel="noopener">Download the brochure</a>'
        gallery = ""
        if x["gallery"]:
            imgs = "".join(f'<img src="/img/{g}.webp" alt="{e(name)} interior, photo {i + 1}" loading="lazy" decoding="async">' for i, g in enumerate(x["gallery"]))
            gallery = f'<section class="section tight cream"><div class="wrap"><h2>Inside {e(name)}</h2><div class="gallery">{imgs}</div><p class="small" style="margin-top:14px">Ask us for the full photo set and a video walk-through.</p></div></section>'
        mapsec = ""
        if x.get("area"):
            q = quote(f"{x['area']}, Accra, Ghana")
            mapsec = f'<section class="section tight"><div class="wrap"><h2>Where it is</h2><p class="lead">{e(name)} is in {e(x["area"])}, Accra. We share the exact site location with your price list.</p><iframe class="map" title="Map of {e(x["area"])}, Accra" loading="lazy" referrerpolicy="no-referrer-when-downgrade" src="https://maps.google.com/maps?q={q}&amp;z=14&amp;output=embed"></iframe></div></section>'
        dev = f'<p class="small">Developer: {e(x["developer"])}</p>' if x.get("developer") else ""
        body = f"""
<section class="page-head"><div class="wrap">
  <nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a><span>/</span><a href="/properties/">Properties</a><span>/</span>{e(name)}</nav>
  <h1>{e(name)}</h1>
  <p class="lead">{e(x['summary'])}</p>
</div></section>
<section class="section"><div class="wrap detail">
  <div class="detail-media"><img src="/img/{x['slug']}.webp" alt="{e(name)}, {e(where(x))}: exterior" width="944" height="1208" fetchpriority="high"></div>
  <div class="detail-panel">
    <div class="card-loc">{e(where(x))}</div>
    <p class="price-label">Price</p>
    <div class="price">{e(price_text(x))}</div>
    <dl class="facts">{facts_html}</dl>
    <div class="panel-ctas">
      <a class="btn btn-copper" href="/contact/?listing={quote(name)}#enquire" data-open-leads data-listing="{e(name)}">Get the price list and payment plan</a>
      <a class="btn btn-wa" href="{e(wa_link(f"Hi Portuphy Estates, I'm interested in {name}."))}" target="_blank" rel="noopener">{WA_ICON}Ask about {e(name)} on WhatsApp</a>
      {brochure}
    </div>
    {dev}
  </div>
</div></section>
<section class="section tight cream"><div class="wrap prose" style="max-width:none">
  <h2>About {e(name)}</h2>
  <p class="lead" style="max-width:820px;color:var(--text)">{e(x['description'])}</p>
  <h3 style="margin-top:28px">Ask us for</h3>
  <ul class="ask-list">
    <li><strong>Unit types and sizes</strong>Floor plans with square metres for each layout.</li>
    <li><strong>Price list</strong>Current prices for every available unit.</li>
    <li><strong>Payment plan</strong>Deposit, instalments and what's due at handover.</li>
    <li><strong>Handover date</strong>The developer's delivery timeline and progress photos.</li>
  </ul>
</div></section>
{gallery}{mapsec}
<section class="section tight"><div class="wrap">
  <div class="section-head"><h2>More properties</h2><a class="btn btn-ghost" href="/properties/">View all</a></div>
  <div class="grid">{''.join(card(o) for o in [o for o in L if o['slug'] != x['slug']][:3])}</div>
</div></section>
{cta_band(name)}
"""
        offer = {"@type": "Offer", "priceCurrency": "USD", "price": x["price_from"], "availability": "https://schema.org/PreOrder"}
        if x.get("price_to"):
            offer = {"@type": "AggregateOffer", "priceCurrency": "USD", "lowPrice": x["price_from"], "highPrice": x["price_to"]}
        ld = {"@context": "https://schema.org", "@type": "RealEstateListing", "name": name, "url": url(f"/properties/{x['slug']}/"),
              "description": x["description"], "image": url(f"/img/{x['slug']}-og.jpg"), "offers": offer,
              "contentLocation": {"@type": "Place", "name": where(x) + ", Ghana"},
              "provider": {"@type": "RealEstateAgent", "name": "Portuphy Estates", "telephone": PHONE}}
        crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": url("/")},
            {"@type": "ListItem", "position": 2, "name": "Properties", "item": url("/properties/")},
            {"@type": "ListItem", "position": 3, "name": name, "item": url(f"/properties/{x['slug']}/")}]}
        loc = x["area"] if x.get("area") else "Accra"
        title = f"{name}, {loc}: {beds_text(x)} {x['type'].lower()}, {price_text(x).replace('From', 'from')} | Portuphy Estates"
        desc = f"{x['summary']} {price_text(x)}. Get the price list, payment plan and brochure from Portuphy Estates, or WhatsApp {PHONE_DISPLAY}."
        write(f"/properties/{x['slug']}/", page(f"/properties/{x['slug']}/", title, desc, body, current="/properties/",
                                                og_image=f"/img/{x['slug']}-og.jpg", listing=name, jsonld=[ld, crumbs]))

    # ---------- About ----------
    about = f"""
<section class="page-head"><div class="wrap">
  <nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a><span>/</span>About</nav>
  <h1>About Portuphy Estates</h1>
  <p class="lead">A real estate brokerage in Accra helping buyers at home and abroad invest in vetted off-plan property.</p>
</div></section>
<section class="section"><div class="wrap split">
  <div>
    <span class="eyebrow">Who we are</span>
    <h2>Let's find the right investment for you</h2>
    <p>Portuphy Estates helps you explore off-plan opportunities in Accra with verified project details, practical guidance and transparent pricing at every step.</p>
    <p>Every project we offer is reviewed for location quality, developer track record and realistic delivery timelines. We give tailored support for remote buying, due diligence, payment planning and documentation, and we put clear contracts, transparent processes and trusted partners first to protect your investment.</p>
    <p>We focus on luxury homes, usually from $50,000 upwards, and work directly with established developers.</p>
    <div class="hero-ctas"><a class="btn btn-copper" href="/contact/">Talk to us</a><a class="btn btn-ghost" href="/partners/">Our developer partners</a></div>
  </div>
  <img src="/img/casa-int-1.webp" alt="Living room and kitchen at Casa Properties" width="758" height="570" loading="lazy">
</div></section>
<section class="section dark"><div class="wrap">
  <span class="eyebrow">Our agents</span>
  <h2 style="color:#fff">A specialist for each community</h2>
  <p class="lead">Each Portuphy agent focuses on one community, so you get someone who knows its prices, developers and streets.</p>
  <ul class="chips" style="margin-top:24px">{''.join(f'<li>{c}</li>' for c in COMMUNITIES)}</ul>
</div></section>
<section class="section cream"><div class="wrap">
  <span class="eyebrow">How we work</span>
  <h2>Buying with Portuphy Estates</h2>
  <ol class="steps" style="margin-top:28px">
    <li><h3>Tell us your goal</h3><p>A home to live in, rental income or both, your budget and preferred areas.</p></li>
    <li><h3>Get a shortlist</h3><p>Price lists, payment plans and brochures for the projects that fit.</p></li>
    <li><h3>View and decide</h3><p>Visit in person or join a video viewing from wherever you are.</p></li>
    <li><h3>Buy with support</h3><p>Due diligence, contracts and payments handled step by step with you.</p></li>
  </ol>
</div></section>
{cta_band()}
"""
    write("/about/", page("/about/", "About Portuphy Estates | Off-plan property brokers in Accra",
                          "Portuphy Estates is an Accra real estate brokerage with specialist agents in Labone, Osu, Airport, East Legon, Cantonments and more, helping local and diaspora buyers invest in vetted off-plan homes.",
                          about, current="/about/", jsonld=[ORG]))

    # ---------- Partners ----------
    pbody = f"""
<section class="page-head"><div class="wrap">
  <nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a><span>/</span>Developer partners</nav>
  <h1>Our developer partners</h1>
  <p class="lead">We sell homes from established developers in Accra, so you can compare projects in one place.</p>
</div></section>
<section class="section"><div class="wrap">
  <ul class="ask-list">
    <li><strong>Established developers</strong>Projects from developers with a record of delivering in Accra.</li>
    <li><strong>Checked before we list</strong>Location, track record and delivery timeline reviewed for every project.</li>
    <li><strong>One point of contact</strong>Compare projects from several developers through one advisor.</li>
  </ul>
  <p class="small" style="margin-top:22px">Are you a developer? <a href="/contact/">Talk to us</a> about listing your project with Portuphy Estates.</p>
</div></section>
{cta_band()}
"""
    write("/partners/", page("/partners/", "Developer partners | Portuphy Estates",
                             "Portuphy Estates sells off-plan homes from established Accra developers, checked for location, track record and delivery before we list them.", pbody))

    # ---------- Contact ----------
    listing_opts = "".join(f'<option>{e(x["name"])}</option>' for x in L)
    area_sel = "".join(f"<option>{e(a)}</option>" for a in COMMUNITIES + ["North Dzorwulu", "Airport West", "Dubai", "Not sure yet"])
    contact = f"""
<section class="page-head"><div class="wrap">
  <nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a><span>/</span>Contact</nav>
  <h1>Contact Portuphy Estates</h1>
  <p class="lead">Ask for price lists, payment plans or a viewing. We usually reply the same day, fastest on WhatsApp.</p>
</div></section>
<section class="section"><div class="wrap contact-grid">
  <div class="form-card" id="enquire">
    <h2 style="font-size:28px">Send an enquiry</h2>
    <form class="form" id="contact-form" novalidate>
      <label>Full name<input name="name" autocomplete="name" required></label>
      <div class="row">
        <label>Email<input name="email" type="email" autocomplete="email" required></label>
        <label>WhatsApp or phone<input name="phone" type="tel" autocomplete="tel" placeholder="+233 55 000 0000" required></label>
      </div>
      <div class="row">
        <label>I want to<select name="goal"><option>Buy a home to live in</option><option>Invest for rental income</option><option>Both</option><option>Book a viewing</option><option>Just exploring</option></select></label>
        <label>Area of interest<select name="area"><option value="">Any area</option>{area_sel}</select></label>
      </div>
      <label>Property (optional)<select name="listing" id="listing-select"><option value="">Not sure yet</option>{listing_opts}</select></label>
      <label>Message (optional)<textarea name="message" placeholder="Budget, timing, number of bedrooms, questions..."></textarea></label>
      <input class="hp" name="company" tabindex="-1" autocomplete="off" aria-hidden="true">
      <label class="consent"><input type="checkbox" name="consent" required><span>Portuphy Estates may contact me by email, phone or WhatsApp about properties. I can opt out at any time. See our <a href="/privacy/">privacy policy</a>.</span></label>
      <p class="err" role="alert"></p>
      <button class="btn btn-copper" type="submit">Send enquiry</button>
    </form>
    <div class="form-done" id="form-done" role="status">
      <h2 style="font-size:28px">Thank you</h2>
      <p>We've received your enquiry and will be in touch soon. For a faster answer, message us on WhatsApp.</p>
      <a class="btn btn-wa" id="done-wa" href="{e(wa_link('Hi Portuphy Estates, I just sent an enquiry.'))}" target="_blank" rel="noopener">{WA_ICON}Chat on WhatsApp</a>
    </div>
  </div>
  <div>
    <ul class="contact-list">
      <li><span class="k">WhatsApp</span><a href="{e(wa_link("Hi Portuphy Estates, I'd like to know more about your properties."))}" target="_blank" rel="noopener">Chat with us</a></li>
      <li><span class="k">Phone</span><a href="tel:{PHONE}">{PHONE_DISPLAY}</a></li>
      <li><span class="k">Email</span><a href="mailto:{EMAIL}">{EMAIL}</a></li>
      <li><span class="k">Office</span><span>Accra, Ghana</span></li>
    </ul>
    <div class="form-card" style="margin-top:28px;background:var(--cream)">
      <h3>Buying from abroad?</h3>
      <p class="small" style="margin:0">We run video viewings, share progress photos and guide you through due diligence and payments, so you can buy without flying in.</p>
    </div>
  </div>
</div></section>
<script>(function(){{var l=new URLSearchParams(location.search).get("listing");if(l){{var s=document.getElementById("listing-select");for(var i=0;i<s.options.length;i++)if(s.options[i].text===l)s.selectedIndex=i;}}}})();</script>
"""
    write("/contact/", page("/contact/", "Contact Portuphy Estates | Accra off-plan property enquiries",
                            f"Send an enquiry, WhatsApp or call Portuphy Estates on {PHONE_DISPLAY} for price lists, payment plans and viewings of off-plan homes in Accra.",
                            contact, current="/contact/", jsonld=[ORG]))

    # ---------- Privacy ----------
    privacy = f"""
<section class="page-head"><div class="wrap"><nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a><span>/</span>Privacy policy</nav><h1>Privacy policy</h1><p class="lead">Last updated: 28 December 2026</p></div></section>
<section class="section"><div class="wrap prose">
<p>Portuphy Estates ("we", "us") is a real estate company based in Accra, Ghana. This policy explains how we collect and use the personal information you give us, including when you sign up or send an enquiry on this website, and when you register for our events through forms on Facebook or Instagram.</p>
<h2>What we collect</h2>
<p>When you fill in one of our forms, we collect the details you provide, such as your full name, email address, phone or WhatsApp number, country, the area and property you are interested in, your message, and your answers to any questions on the form.</p>
<p>When you use a form on this website, we also record the page you sent it from, the website that referred you, and any campaign tag in the page address, so we know which listing or advert you came from.</p>
<h2>How we use it</h2>
<ul>
<li>To answer your enquiry and send you the price lists, payment plans or brochures you asked for.</li>
<li>To register you for the event or service you signed up for, and to send you confirmations, reminders and event details.</li>
<li>To contact you by email, phone or WhatsApp about property opportunities and future events that may interest you. You can ask us to stop at any time.</li>
</ul>
<h2>Who we share it with</h2>
<p>We do not sell your personal information. We may share it with event partners and service providers who help us run our website, events and communications (for example, Google, which stores website enquiries for us, and email or customer management tools), only for the purposes above. We may also disclose it where the law requires us to.</p>
<h2>How long we keep it</h2>
<p>We keep your information only as long as we need it for the purposes above, or as required by law.</p>
<h2>Your rights</h2>
<p>You can ask us to access, correct or delete your personal information, or to stop contacting you. We handle personal data in line with Ghana's Data Protection Act, 2012 (Act 843) and other laws that apply.</p>
<h2>Contact us</h2>
<p>To make a request or ask a question about this policy, email <a href="mailto:{EMAIL}">{EMAIL}</a>, call or WhatsApp <a href="tel:{PHONE}">{PHONE_DISPLAY}</a>, or send a message to Portuphy Estates on our Facebook or Instagram page.</p>
<h2>Changes</h2>
<p>We may update this policy from time to time. The date at the top shows when it last changed.</p>
</div></section>
"""
    write("/privacy/", page("/privacy/", "Privacy policy | Portuphy Estates",
                            "How Portuphy Estates collects, uses and protects the personal information you share through our website and event forms.", privacy))

    # ---------- Terms ----------
    terms = f"""
<section class="page-head"><div class="wrap"><nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a><span>/</span>Terms of use</nav><h1>Terms of use</h1><p class="lead">Last updated: 28 December 2026</p></div></section>
<section class="section"><div class="wrap prose">
<p>These terms apply to your use of portuphyestates.com, run by Portuphy Estates, Accra, Ghana. By using the website you accept them.</p>
<h2>Property information</h2>
<p>Listings, prices, payment plans, sizes, images and handover dates come from the developers and are shared in good faith. They can change without notice and do not form an offer or a contract. Images may be artist's impressions. Please confirm all details with us in writing before you make any decision or payment.</p>
<h2>No financial or legal advice</h2>
<p>Information on this website is general guidance and is not financial, tax or legal advice. We recommend you take independent advice before you buy.</p>
<h2>Payments</h2>
<p>Never send money based only on information on this website. Payment details for any purchase are confirmed in your contract with the developer or with us in writing. If anyone contacts you with changed payment details, call us on {PHONE_DISPLAY} before you pay.</p>
<h2>Brochures and content</h2>
<p>Brochures belong to their developers. Website text, design and the Portuphy Estates name and logo belong to Portuphy Estates and may not be copied without our permission.</p>
<h2>Links to other websites</h2>
<p>We are not responsible for the content of websites we link to.</p>
<h2>Liability</h2>
<p>To the extent the law allows, Portuphy Estates is not liable for any loss arising from use of this website or reliance on its content.</p>
<h2>Governing law</h2>
<p>These terms are governed by the laws of Ghana.</p>
<h2>Contact</h2>
<p>Questions about these terms: <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
</div></section>
"""
    write("/terms/", page("/terms/", "Terms of use | Portuphy Estates", "The terms that apply to using the Portuphy Estates website and its property information.", terms))

    # ---------- Redirects from the old site's addresses ----------
    def redirect(path, target, title):
        write(path, f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>{e(title)}</title><meta name="robots" content="noindex"><link rel="canonical" href="{e(url(target))}"><meta http-equiv="refresh" content="0; url={e(target)}"></head><body><p><a href="{e(target)}">Continue to {e(title)}</a></p></body></html>""")
    redirect("/apartments/", "/properties/", "Properties")
    ids = {x["slug"]: x["slug"] for x in L}
    ids["le-ceil"] = "le-ciel"
    write("/apartments-details/", f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Property | Portuphy Estates</title><meta name="robots" content="noindex">
<script>var m={json.dumps(ids)};var id=new URLSearchParams(location.search).get("id");location.replace(m[id]?"/properties/"+m[id]+"/":"/properties/");</script></head>
<body><p><a href="/properties/">See all properties</a></p></body></html>""")

    # ---------- 404, sitemap, robots ----------
    nf = """<section class="page-head"><div class="wrap"><h1>Page not found</h1><p class="lead">That page has moved or doesn't exist.</p></div></section>
<section class="section"><div class="wrap"><a class="btn btn-copper" href="/properties/">See all properties</a> <a class="btn btn-ghost" href="/">Go home</a></div></section>"""
    open(os.path.join(OUT, "404.html"), "w").write(page("/404.html", "Page not found | Portuphy Estates", "This page could not be found.", nf))
    paths = ["/", "/properties/", "/about/", "/contact/", "/partners/", "/privacy/", "/terms/"] + [f"/properties/{x['slug']}/" for x in L]
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(
        f"  <url><loc>{url(p)}</loc><lastmod>{TODAY}</lastmod></url>\n" for p in paths) + "</urlset>\n"
    open(os.path.join(OUT, "sitemap.xml"), "w").write(sm)
    robots = f"User-agent: *\nAllow: /\nSitemap: {url('/sitemap.xml')}\n" if LIVE else "User-agent: *\nDisallow: /\n"
    open(os.path.join(OUT, "robots.txt"), "w").write(robots)
    print(f"Built {len(paths)} pages into {OUT} for {SITE_URL} ({'live' if LIVE else 'preview'})")


if __name__ == "__main__":
    build()
