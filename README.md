# Cascadia

A design system for small web apps: Pacific Northwest ground, motorsport livery, control-room readouts. It grew out of a set of household apps and is free for anyone to use (MIT).

One stylesheet. Three self-hosted fonts (Inter, Saira Condensed, JetBrains Mono). Two modes, **Dusk** (dark) and **Dawn** (light), following the system by default. Ink is the action, gold the highlight, racing flags are status, and each app's identity color lives only in its header and its map.

## What's in here

- **`cascadia.css`** + **`fonts/`**: the stylesheet. Keep `fonts/` beside it.
- **`DESIGN.md`**: the rulebook: tokens, type, components, theming an app, rules. Written for humans and coding assistants alike.
- **`maps/`**: the demo's map textures (black, tinted by CSS).
- **`tailwind/cascadia.css`**: optional Tailwind v4 mapping onto Cascadia's variables.
- **`tools/`**: design-time utilities, not shipped: `maps.py` (draw a map from a motif and a seed) and `contrast.py` (check every color pair in both modes).
- **`index.html`**: the demo, switchable by mode, identity color and map. **[View it on GitHub Pages](https://aaronmiler.github.io/cascadia-design-system/)**.

## Quick start

1. Copy `cascadia.css` and `fonts/` into one served folder of the project.
2. Load it before the app's own styles, and set the mode on `<html>`:
   ```html
   <html data-theme="auto">
     <link rel="stylesheet" href="/assets/cascadia.css" />
     <link rel="stylesheet" href="/assets/app.css" />
   </html>
   ```
3. In the app stylesheet, set its identity color, tint and (optionally) map: see DESIGN.md, Theming an app.
4. Build with the classes in DESIGN.md (`.nav-bar`, `.page-head`, `.btn--primary`, `.card`, `.badge`, `.flag-*`, …).

Tailwind apps: see DESIGN.md, Turning it on, for the layer setup.

## Distribution

Copy the files; no build step. When the design system changes, copy the new versions in. Never edit an app's copy: override tokens in the app stylesheet instead.

## History

Cascadia started as a calmer look (green nav, per-app accent buttons, rounded corners), retired in December 2026. It's preserved at the git tag `v0-classic`.
