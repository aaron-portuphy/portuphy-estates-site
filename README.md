# Portuphy Estates website

Plain, pre-rendered HTML built from `data/listings.json` by `build.py`.

- Build: `SITE_URL=https://portuphyestates.com python3 build.py` (output in `public/`).
- Any other SITE_URL builds a preview: a banner shows and search engines are told not to index it.
- `LEADS_ENDPOINT`: the Google Apps Script web app URL that receives sign-ups and enquiries. Empty = preview mode, nothing is sent.
- `BROCHURE_BASE`: where brochure PDFs are served from (default: the current site's /brochures/ folder).
- Edit listings in `data/listings.json`; photos go in `static/img/` as `<slug>.webp`, `<slug>-card.webp` and `<slug>-og.jpg`.
- `tools/google-sheet-receiver.gs`: the Apps Script that writes sign-ups to a Google Sheet.
