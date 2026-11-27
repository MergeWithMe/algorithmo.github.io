# algorithmo.de

Portfolio site of Algorithmo GmbH. Plain Hugo, no theme, no Node build step. Deployed to GitHub Pages by
[.github/workflows/hugo.yaml](.github/workflows/hugo.yaml) on every push to `main`.

## Run locally

```sh
hugo server
```

Needs Hugo extended 0.156 or newer (CI uses 0.169.0).

## Where things live

| What | Where |
|---|---|
| Products on the home page | `data/projects.yaml` |
| Product screenshots (2880×1800, light theme) | `assets/images/projects/<slug>.jpg` |
| Hero logo (inline SVG, owl eyes follow the pointer) | `assets/images/logo-hero.svg`, `assets/js/owl.js` |
| Styles | `assets/css/main.css` |
| Legal pages (EN + DE) | `content/legal-notice.md`, `privacy.md`, `impressum.md`, `datenschutz.md` |
| Company details used in footer and schema | `[params]` in `hugo.toml` |
| Logo files and generator | `brand/` |

## Add a product

1. Add an entry to `data/projects.yaml` (name, slug, url, domain, summary, status, two brand colours).
2. Save a 2880×1800 screenshot as `assets/images/projects/<slug>.jpg`.
3. Mention the domain in the "Links to our products" section of both privacy pages.
