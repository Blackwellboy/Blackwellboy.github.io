# blackwellboy.github.io

Public site for the Blackwellboy identity, served by GitHub Pages from `main`.
No framework. The only client JavaScript is `rig.js`, which draws the scroll-driven GPU build on the home page from pre-rendered frames in `rig/`. The Blender source is in `tools/gpu-scene/`.

Live: https://blackwellboy.github.io/

## Information architecture

The site is deliberately a curated public layer over the GitHub repos rather than a copy of them.

- `index.html` — Home: role, BloodEngine, open-source work, selected builds, expertise, contact
- `hardware.html` — for hardware companies: what gets measured, what they get, ground rules, how to start
- `support.html` — donations (GitHub Sponsors, Buy Me a Coffee), hardware, what support pays for
- `engines.html` — BloodEngine, the JANG stack, merged work, public builds and credit
- `work.html` — projects, strongest deployments, failure files, selected research, reproduction links
- `models.html` — model wall, with evidence-depth labels: deployment, campaign, targeted test, control
- `tools.html` — diagnosis workflow, Minefield tools, playbooks, deployment references and integrity
- `about.html` — rack-to-runtime background, test taxonomy, hardware/runtimes, external uptake
- `corrections.html` — retractions, narrowed claims and correction propagation

The source for each page is its matching `*.template.html`; generated `*.html` files are committed because GitHub Pages serves directly from the branch.

## Editorial rules

The website tells the story; GitHub holds the receipts.

- Lead with the result or the failure mechanism, not a wall of methodology.
- Keep exact conditions attached to fixed-run measurements.
- Do not turn a lane-specific speed result into a universal model-speed claim.
- Do not turn upstream, contributor or registry evidence into a first-hand claim.
- The Models page must preserve evidence depth. A targeted test is not a full campaign.
- Negative results and corrections are first-class work, not footnotes.
- Dense methodology belongs in `<details>` blocks or the linked repository, not in the first paragraph a visitor sees.
- Facts about the current state of `model-serving-minefield` should be generated from that repository rather than typed by hand.

## Design rules

One typeface (Hanken Grotesk, self-hosted in `fonts/`), one accent colour, generous spacing. Everything is in `site.css`.

- Plain, professional wording. Short headings that say what the section holds; no slogans.
- The accent is for the main button, the role line and small labels.
- Keep `--ground` at `#07080b`: the GPU frames and `rig.js` blend into that exact colour.
- The navigation, footer and shared head tags live in `partials/` and are filled in by `build.py`.
- `blackwellboy.jpg` is the social image and `blackwellboy-1400.jpg` is used by the GitHub profile, so keep both.

## Build

Registry-derived tokens (`{{REG_*}}`, contributor counts, doctor checks, etc.) are substituted from a checked-out copy of `model-serving-minefield`.

```bash
python3 build.py --registry /path/to/model-serving-minefield --all
python3 build.py --registry /path/to/model-serving-minefield --all --check
```

Merged pull request counts (`{{PR_*}}`) come from `stats.json`. CI runs `refresh_stats.py` on `main`, which updates that file once a day from GitHub search. If it is down, the last numbers stay, with their date. Never type these numbers into a template.

On pull requests, CI checks that every generated page matches a fresh render. On `main`, the workflow renders all pages and commits only when the rendered bytes change. Edit templates, not generated files.

`build.py --all` discovers every `*.template.html`, so adding a page means adding both its template and its generated neighbour to the branch; no hard-coded page list is required.

## Public evidence sources used by the site

The site should prefer stable public surfaces:

- `Blackwellboy/model-serving-minefield` — registry, model/stack maps, playbooks, doctor, integrity
- `Blackwellboy/model-serving-minefield-evidence` — scrubbed public study bundles
- `Blackwellboy/laguna-s21-lab` — detailed single-model research programme
- `Blackwellboy/kimi-k3-neuron-tp3-dgxspark-recipe` — public Kimi K3 SparkInfer recipe snapshot
- `Blackwellboy/Hy3-295B-NVFP4-MTP-Dual-DGX-Spark` — Hy3 deployment recipe and measurements
- `Blackwellboy/MiniMax-M3-2x-DGX-Spark-stock-driver` — MiniMax stock-driver lane and failure analysis

Private repos can inform future work, but unpublished private campaign state must not leak onto the public site.

## Custom domain (optional)

To point a custom domain at the site:

1. add a `CNAME` file containing the bare domain;
2. configure DNS for GitHub Pages;
3. set the domain under repository Settings → Pages and enable HTTPS.

Internal asset/page links are relative so branch previews continue to work. Open Graph image URLs are absolute to `https://blackwellboy.github.io/blackwellboy.jpg` and can be changed later if a custom domain becomes canonical.

## Hardware wording

Never say how much hardware Blackwellboy has. Name the platforms only (DGX Spark, RTX 5090, RTX 3090, Apple Silicon with MLX, B200/B300, NVL72 experience). A count is fine only as what a public build needs (the `Needs` column on Engines).

No benchmark-board ranks or scores anywhere on the site.

`heads/*.webp` are page-header pictures, taken from the home page's GPU frames in `rig/l/`.

`logo.svg` is the BB mark redrawn from `blackwellboy.jpg`; `wordmark.webp` is the lettering cut from the same picture.
