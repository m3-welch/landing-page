# landing-page

Pixel-art "choose your fighter" landing page. Plain HTML/CSS/JS, no build step.

```
index.html            page-select screen (one .bar per page)
about/ contact/       inner pages (Herdr Plugins links out to herdr.morganwel.ch)
assets/base.css       fonts, top HUD bar, scanlines (shared)
assets/select.css     the skewed bars
assets/select.js      hover / keyboard / touch / pick behaviour
assets/icons.js       16x16 pixel icons, drawn as SVG from text grids
assets/page.css       inner page layout
tools/pixelart.py     draws the About page illustrations (about/img/*.png)
```

**Deploy:** pushes to `main` publish the site to GitHub Pages via
`.github/workflows/pages.yml` (Settings → Pages → Source must be "GitHub Actions").

Run locally: `python3 -m http.server` and open http://localhost:8000
(folder links like `about/` need a server, not `file://`).

**Unlock a page:** in `index.html`, replace a `<div class="bar locked">` with an
`<a class="bar" href="...">` like the existing ones, pick a colour (`--c`),
and an icon (`data-icon`, add new ones to `ICONS` in `assets/icons.js`).

All titles share one font size, set so the biggest spans ~65% of the bar width (`--title-fill`); use `<br>`
in a label to split it over lines.

**Tweak the look:** `--skew` / `--tan` (lean), `--gap`, `--grow` (hover width), `--title-fill`
at the top of `assets/select.css`.
