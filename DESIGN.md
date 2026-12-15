# Cascadia Design System

A design system for small web apps. Pacific Northwest ground (place names, topo maps, the PNW palette) with motorsport livery and a control-room feel on top. It grew out of a set of household apps; anyone can use it (MIT). Two modes, both required for every app:

- **Dusk**: dark (`data-theme="dark"`)
- **Dawn**: light (no `data-theme`)
- `data-theme="auto"` follows the system. This is the default for every app; each app also offers a toggle that remembers the choice.

Dusk and Dawn are display names, for docs and toggles. In code the values stay `dark`, `light` and `auto`.

This file is the rulebook. To put an app on it, start at **Turning it on** below. The demo is `index.html`, online at https://aaronmiler.github.io/cascadia-design-system/ (to try unpushed changes, run `yarn demo`).

## Files

| File                    | What it is                                                                                                                                                                                  |
| ----------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `cascadia.css`          | The stylesheet: tokens, both modes, every component.                                                                                                                                        |
| `fonts/`                | Inter, Saira Condensed (600, 700), JetBrains Mono. Self-hosted, latin subset. Keep next to `cascadia.css`.                                                                                  |
| `tailwind/cascadia.css` | Tailwind v4 `@theme` mapping onto the same variables.                                                                                                                                       |
| `maps/`                 | The demo's map textures (`demo-<motif>.svg`), black on transparent and tinted by CSS. Draw an app's own with `tools/maps.py`.                                                               |
| `tools/`                | Design-time utilities, not shipped to apps. `maps.py` draws maps from a motif and a seed; `contrast.py` checks every token pair in both modes and must pass before shipping a color change. |
| `index.html`            | Live demo: every component, switchable by mode, identity color and map. Online at https://aaronmiler.github.io/cascadia-design-system/.                                                     |

## Turning it on

Install with `yarn add github:aaronmiler/cascadia-design-system#<tag>`, then load the stylesheet (or, with no build step, copy `cascadia.css` and `fonts/` from `node_modules/@aaronmiler/cascadia/` into a served folder):

```html
<html data-theme="auto">
  <link rel="stylesheet" href="cascadia.css" />
  <link rel="stylesheet" href="app.css" />
  <!-- the app's theme values and its own styles -->
</html>
```

Put `data-theme` on `<html>` before first paint (server-side, or an inline script reading the stored choice) so there is no flash.

**Tailwind apps** import it into a cascade layer between Tailwind's `theme` and `utilities`, then the mapping:

```css
@layer theme, base, cascadia, components, utilities;
@import "tailwindcss";
@import "@aaronmiler/cascadia/cascadia.css" layer(cascadia);
@import "@aaronmiler/cascadia/tailwind/cascadia.css";
```

After `theme`, so Cascadia's `:root` tokens win over Tailwind's theme variables of the same name. Before `utilities`, so the reset and component rules don't beat utility classes.

## Principles

1. **Ink is the action.** The primary control is a plain square ink fill: white on dark, black on light. One per view.
2. **Gold is the highlight.** "You are here", countdowns, eyebrows, the focused field's edge. Never a control, never status.
3. **Flags are status.** Red, yellow (lemon), green, blue, purple (personal best), gray. Nothing else signals state.
4. **Identity lives in the chrome.** An app's color appears only in the header and tab bar (wordmark, glyph, active tab, hairline) and in its map. Never on buttons, links, charts or status.
5. **Square, with one exception.** Radius is 0 everywhere. A radio stays round. The chamfer is for signs, never controls.
6. **The place is the texture.** Each app's map is its one piece of texture, drawn from its world. The PNW palette feeds the chart categories.

## Tokens

All color tokens are `light-dark(dawn, dusk)` pairs; a mode switch only flips `color-scheme`. Components read these; app code should too. Tokens sit on plain `:root`, so an app's own `:root` block (loaded after) wins.

### Surfaces and text

| Token                    | Dawn      | Dusk      | Use                                       |
| ------------------------ | --------- | --------- | ----------------------------------------- |
| `--color-bg`             | app tint  | app tint  | Page background (from `--app-tint`)       |
| `--color-surface`        | `#FFFFFF` | `#15181C` | Cards, tables, inputs                     |
| `--color-surface-alt`    | `#F0F2F5` | `#1C1F23` | Callouts, hover rows, code                |
| `--color-text`           | `#15181C` | `#F2F4F7` | Headings, values, ink                     |
| `--color-text-secondary` | `#3A3F47` | `#C4C9D0` | Body                                      |
| `--color-text-muted`     | `#5B616B` | `#A1A8B2` | Labels, meta, mono readouts               |
| `--color-border`         | `#E3E6EA` | `#2A2E34` | Hairlines                                 |
| `--color-border-strong`  | `#CDD2D8` | `#3A3F47` | Secondary button edges, table header rule |
| `--color-border-input`   | `#80878F` | `#6B727C` | Form field edges (3:1)                    |
| `--color-chrome`         | `#08090B` | `#08090B` | Header, tab bar, toasts, pit board        |

### Action, highlight, focus

| Token                                  | Dawn                  | Dusk                  |
| -------------------------------------- | --------------------- | --------------------- |
| `--color-action` / `--color-on-action` | `#15181C` / `#FFFFFF` | `#F2F4F7` / `#0D0F12` |
| `--color-highlight`                    | `#8A6100`             | `#E4A520`             |
| `--color-focus` (2px ring, 2px out)    | `#1F5FAE`             | `#8FB1F3`             |
| `--color-destructive` / `-fg`          | `#B3261E` / `#A8231B` | `#C22D22` / `#F08A82` |

### Flags

Each flag has a text value, a `-fill` for solid plates and the switch, a `-line` for thin marks (edges, bars, progress), and a `-soft` background for alerts. Lines meet 3:1 on every surface; fills don't have to, because they carry text.

| Flag   | Means                  | Text (Dawn / Dusk)    | Fill                        | Line                  |
| ------ | ---------------------- | --------------------- | --------------------------- | --------------------- |
| red    | Open, failing, error   | `#A8231B` / `#F08A82` | `#B3261E` / `#C22D22`       | `#B3261E` / `#D13A2E` |
| yellow | Needs attention, stale | `#7A5A00` / `#F2DC4A` | `#F2DC4A` (lemon, ink text) | `#9E8400` / `#F2DC4A` |
| green  | Resolved, healthy, on  | `#17703A` / `#6FD394` | `#17703A` / `#22784F`       | same as fill          |
| blue   | In progress, info      | `#1F4FAE` / `#8FB1F3` | `#1F4FAE` / `#3A6FD8`       | same as fill          |
| purple | Personal best          | `#6A3FB0` / `#C6A8F0` | `#6A3FB0` / `#7A4BC2`       | `#6A3FB0` / `#8656CC` |
| gray   | Neutral, draft         | `#5B616B` / `#A1A8B2` | `#5B616B` / `#4B525C`       | `#5B616B` / `#6B727C` |

Put `.flag-red` (etc.) on an element and the component reads it: `.edge` draws a left stripe, `.stat-card` a bottom bar, `.callout` its edge and `.progress-fill` its bar, all in the line value; `.badge` takes the text color, `.badge--solid` the fill, `.readout` the dot. In app CSS, draw a status line with `var(--flag-line)` (or `--flag-<name>-line`), never the fill.

The `--tint-{positive,warning,negative,neutral,info}-bg/-fg` pairs point at the flags (green, yellow, red, gray, blue).

### Charts

Ink first. One series is `--chart-ink`. A comparison adds `--chart-muted`. Categories use `--chart-1`…`--chart-5` in order: slate, madrone, trout, huckleberry, moss. Gridlines are `--chart-grid`. Flags appear in a chart only as threshold marks (a red line at the limit), never as series colors.

### Per app (set in the app's stylesheet)

| Token               | What                                                                                                                                                                  |
| ------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `--app-mark`        | Wordmark and glyph color on the chrome                                                                                                                                |
| `--app-block`       | Active nav tab fill; black text sits on it                                                                                                                            |
| `--app-tint`        | `light-dark(dawn tint, dusk tint)` page background                                                                                                                    |
| `--app-map-image`   | `url("/assets/maps/map-<app>.svg")`, an absolute path, same-origin. One file for both modes. Unset means no map; never `none`.                                        |
| `--app-map-color`   | `light-dark(dawn shade, dusk shade)`: the map's line color. Dusk is usually `--app-mark`; Dawn a darker shade of it. Defaults to a mix of block and black / the mark. |
| `--app-map-opacity` | Default `0.28`. Lower it if the map fights content.                                                                                                                   |

Maps are black drawings used as a mask and tinted with `--app-map-color`, so any map works with any identity color. The older per-mode pair (`--app-map-light`, `--app-map-dark`) is still honored.

### Spacing, motion, shape

- Spacing: base 4px, `--space-1` (4px) through `--space-20` (80px): `4 · 8 · 12 · 16 · 20 · 24 · 32 · 40 · 48 · 64 · 80`.
- Motion: `--duration-fast` (120ms) for hovers and presses, `--duration-base` (180ms) for larger surfaces, `--ease` for everything. Snap, then settle. Transition named properties, never `all`. `prefers-reduced-motion` flattens everything (built in).
- Radius: `--radius-sm/md/lg` are 0. `--radius-pill` exists but nothing in the system uses it.
- Depth: flat. Borders and surface shifts first; `--shadow-1..3` only for menus, modals and toasts.

### Legacy aliases

Older apps and app code still reference these; they resolve to current tokens so nothing breaks. Don't set them in an app.

| Alias                                                          | Resolves to                               |
| -------------------------------------------------------------- | ----------------------------------------- |
| `--app-accent` / `--app-accent-hover`                          | `--color-action` / `--color-action-hover` |
| `--color-on-accent`                                            | `--color-on-action`                       |
| `--interactive-active`, `--interactive-focus`, `--destructive` | action-active, focus, destructive         |
| `--color-brand` / `--color-brand-fg`                           | `--color-chrome` / `--color-text`         |
| `.text-green`, `.text-accent`, `.text-driftwood`               | ink, ink, muted                           |

The raw PNW palette (`--cascadia-green`, `--oregon-gold`, `--timber`, …) stays defined as constants. Components never read it.

## Type

| Role    | Face                      | Where                                                                                       |
| ------- | ------------------------- | ------------------------------------------------------------------------------------------- |
| Display | Saira Condensed 700, caps | `.page-heading`, `.section-heading`, `.display-hero`, `.stat-value`, `.modal-title`, plates |
| Body    | Inter 400 / 500 / 600     | Text, inputs; 600 for button labels, card titles, `.label`                                  |
| Mono    | JetBrains Mono 400 / 500  | `.mono`, `code`, nav links, readouts, ids, timestamps, counts                               |

- `.label` / `.caption`: 11px, 600, `0.14em` tracking, caps, muted. Section labels; numbered (`01 // Tasks`) at intensity 3+.
- `.eyebrow`: same, in the highlight color, above a page heading.
- **`.mono` vs `code`:** `.mono` for names and values the app shows as data: repo and user names, ids, versions, gem or package names, job classes, timestamps, counts. `<code>` (gray box) only for things a person would type or paste: filenames, env vars, config keys, commands, code examples in prose.
- Body text stays sentence case. Caps are for display type, labels, buttons and mono readouts only.
- Inputs are 16px, so iOS doesn't zoom on focus. Tables and stat values use tabular figures (`.tabular` utility too).
- The fonts are the latin subset: `−` (U+2212), `×` and `·` render in-face; arrows, triangles and Δ are not in any of the faces. In UI, use Lucide icons (`chevron-down`, `arrow-right`, `triangle`) at 1em; arrows inside prose or data may stay as text and fall back to the system font.

## Shape, motion, texture

- Radius 0. Radios are round. No pills.
- Chamfer (`--chamfer`, 12px; 16px on the pit board) only on `.callout` and `.pit-board`. A clip-path also clips the focus ring, which is one reason it never goes on a control.
- Pulse (`.live`) only for live states.
- Toasts and modals enter with a fade and a 4px settle at `--duration-fast`; a modal's backdrop just fades. To remove one, add `.is-leaving` (keep `.is-visible` on a backdrop), then take it out on its own `animationend`, with a short timer as a fallback since background tabs can skip the event. `index.html` has a working example.
- Texture: the app's map in `.page-head` and empty states. Nowhere else.
- The page head shows the map as a wide strip (about 5:1, centered) that fades out on every side. Texture maps can crop anywhere; a map with a focal point must fit everything named into the middle band of its 1200x600 canvas, as the circuit motif's track labels do.

## Components

| Component                                                              | Look                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  |
| ---------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `.nav-bar`                                                             | Readout header: chrome background in both modes, `.app-name` with `.app-glyph` in `--app-mark`, mono links, active link filled with `--app-block`, `.readouts` and `.nav-actions` on the right. Sticky. On phones the links move into a drawer: give `.nav-links` an `id` and `popover`, and add `<button class="nav-burger btn btn--ghost btn--icon" popovertarget="<id>" aria-label="Menu">` last in the header. No JS; a single-page app calls `hidePopover()` on the list when a link is clicked. |
| `.tab-bar`                                                             | Mobile bottom nav below 640px. Chrome; active item filled with `--app-block`. Add `.has-tab-bar` to `<body>` so content, FABs and toasts clear it.                                                                                                                                                                                                                                                                                                                                                    |
| `.page-head`                                                           | Eyebrow + page heading with the app map behind                                                                                                                                                                                                                                                                                                                                                                                                                                                        |
| `.btn--primary`                                                        | Ink fill. At most one per view, and only for the view's main next step. Many views have none. Right-most in a group.                                                                                                                                                                                                                                                                                                                                                                                  |
| `.btn--secondary`                                                      | Outline, ink text                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     |
| `.btn--ghost`                                                          | Ink text, no box; standalone links                                                                                                                                                                                                                                                                                                                                                                                                                                                                    |
| `.btn--destructive`                                                    | Red outline; fills only inside `.modal` or with `.btn--confirm`                                                                                                                                                                                                                                                                                                                                                                                                                                       |
| `.btn--compact`, `.btn--large`, `.btn--icon`                           | 32px, 52px, square 40px (icon needs `aria-label`)                                                                                                                                                                                                                                                                                                                                                                                                                                                     |
| `.fab`                                                                 | Square ink button, fixed bottom-right; the one primary action on mobile                                                                                                                                                                                                                                                                                                                                                                                                                               |
| `.card`                                                                | Square, 1px border. `.card--surface` for the alt fill, `.card--interactive` for a hover edge. `.ticked` adds a highlight corner bracket (intensity 4+).                                                                                                                                                                                                                                                                                                                                               |
| `.callout`                                                             | Chamfered sign: next up, a PB, a notice. Not interactive.                                                                                                                                                                                                                                                                                                                                                                                                                                             |
| `.pit-board`                                                           | Big-number sign, dark in both modes                                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| `.stat-card` / `.stat-value` / `.stat-label`                           | Left-aligned, Saira numerals, flag bar along the bottom                                                                                                                                                                                                                                                                                                                                                                                                                                               |
| `.countdown`                                                           | Time left in Saira tabular numerals; `.countdown-unit` for D/H/M labels. Highlight color; `.flag-red` plus `.live` when it's close. The app runs the clock.                                                                                                                                                                                                                                                                                                                                           |
| `.badge` / `.plate`                                                    | Square outlined plate in display caps; `.badge--solid` fills; variants `--neutral`, `--positive`, `--warning`, `--negative`, `--info`, `--pb`, `--accent`                                                                                                                                                                                                                                                                                                                                             |
| `.alert`                                                               | Soft flag background, flag edge, caps title. `.alert--hatch` hazard stripe (intensity 4+). `.alert--flash` pulses its flag twice when it appears, only for something that just changed; add the class again to replay. Says what happened and what to do next.                                                                                                                                                                                                                                        |
| `.toast`                                                               | Chrome, underlined action. Confirms in the action's words: "Publish" → "Published".                                                                                                                                                                                                                                                                                                                                                                                                                   |
| `.form-*`                                                              | Caps labels, square 40px fields, ink focus edge with a highlight bar, `aria-invalid` red edge, `.form-help`, `.form-help--error`, `.form-row`                                                                                                                                                                                                                                                                                                                                                         |
| `.form-checkbox` / `.form-radio`                                       | Ink when checked; wrap in `.form-check` (44px tap target)                                                                                                                                                                                                                                                                                                                                                                                                                                             |
| `.switch`                                                              | Square; on is the green flag fill                                                                                                                                                                                                                                                                                                                                                                                                                                                                     |
| `.form-range`                                                          | Native range slider: square ink thumb, hairline track. Set `--fill` (0%–100%) on input and the track fills in ink; Firefox fills on its own.                                                                                                                                                                                                                                                                                                                                                          |
| tables                                                                 | Caps headers, no zebra, hover row; status via `.edge.flag-*` on the first cell. Wrap in `.table-container`.                                                                                                                                                                                                                                                                                                                                                                                           |
| `.tabs`                                                                | Caps, ink underline                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| `.segmented`                                                           | Pick one of a few ranges or views. Selected segment looks like the active tab (lighter fill, ink underline), never the primary fill                                                                                                                                                                                                                                                                                                                                                                   |
| `.menu` / `.menu-item`                                                 | Dropdown panel; `.menu-item--destructive`, `.menu-divider`. In the header it can sit in the trigger's `.nav-links` `<li>`; nav-link styles only reach the list's own links and buttons.                                                                                                                                                                                                                                                                                                               |
| `.popover`                                                             | A panel opened by `<button popovertarget>` on `<div class="popover" popover>`. No JS: outside click, Escape and focus come from the browser. Sits under its button and flips when there's no room. Use `.menu` for a list of actions, `.popover` for anything else (filters, details).                                                                                                                                                                                                                |
| `.collapsible`                                                         | Native `<details>` with a mono caps `<summary>` and a `.collapsible-body`. No JS. Stacked ones read as an accordion; a shared `name` keeps one open at a time.                                                                                                                                                                                                                                                                                                                                        |
| `.breadcrumbs`                                                         | Mono caps, `//` separator. Wrap the `<ol>` in `<nav aria-label="Breadcrumb">`. Its links never take the global underline.                                                                                                                                                                                                                                                                                                                                                                             |
| `.progress`                                                            | 6px square bar; ink fill unless flagged                                                                                                                                                                                                                                                                                                                                                                                                                                                               |
| `.meter`                                                               | A level or quantity (storage, battery, load) in segments: `style="--value: .42"` (0 to 1) with `role="meter"` and `aria-value*`. `.flag-*` marks a threshold; `.meter--compact` is 5 thin segments for tables. `.progress` is for a task finishing.                                                                                                                                                                                                                                                   |
| `.skeleton`                                                            | Loading blocks with a shimmer, a tint of the text color so they show on any surface; match the shape of what's coming                                                                                                                                                                                                                                                                                                                                                                                 |
| `.empty-state`                                                         | Display caps title, one-sentence description, a next step                                                                                                                                                                                                                                                                                                                                                                                                                                             |
| `.modal`                                                               | Ink top rule                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          |
| `.readout`, `.edge`, `.flag-*`, `.label`, `.eyebrow`, `.mono`, `.live` | Utilities (see above)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |

Tooltips are deliberately omitted: CSS-only tooltips are hostile to touch. Put the information in visible text, a caption, or an alert.

## Layout

- `.page-container`: 1024px max, centered; 16 / 24 / 32px side padding on phone / tablet / desktop.
- Breakpoints: phone below 640px (single column, `.tab-bar`, full-width fields and toasts), tablet 640–1024px, desktop above.
- `.card-grid`: 1 → 2 → 3 columns.
- Generous between sections, dense where data lives. Minimum tap target 44px. Mobile-first.

## Theming an app

Every app shares everything above. What makes one app look like itself is a handful of values, set once in the app's stylesheet:

```css
:root {
  --app-mark: #6fd6c8; /* identity color on the chrome */
  --app-block: #3bb3a3; /* active tab; black text sits on it */
  --app-tint: light-dark(#f1f7f6, #0a1010); /* page background, Dawn / Dusk */
  --app-map-image: url("/assets/maps/map-myapp.svg");
  --app-map-color: light-dark(#2a8276, #6fd6c8);
}
```

- **Identity color** (`--app-mark`, `--app-block`): any hue that doesn't read as a flag (red, lemon, green, blue, purple). It appears only in the chrome and the map.
- **Tint** (`--app-tint`): the identity hue at under 3% chroma, one value per mode. Someone should notice it only next to another app.
- **Map** (optional): draw one with `tools/maps.py` from a motif (peak, river, weather, chart, fields, circuit) and a seed, and serve it from the app. Pin the settings with `--pins` once it looks right.
- **Glyph** (optional): a 24px line icon with `stroke="currentColor"` and `class="app-glyph"`, inline inside `.app-name`. It takes `--app-mark`.
- **Intensity**: 1 to 5, below.

Before settling on an identity, run `python3 tools/contrast.py --app <name> <mark> <block> <dawn tint> <dusk tint>`: black on the block must reach 4.5:1, the mark on the chrome 3:1, and all text on both tints must pass.

### Intensity

Intensity is volume, not content. A level never hides anything: whatever a screen shows at 4, it shows at 1, quieter. Each level includes the ones below it.

| Level | Turns up                                                                                                                                         |
| ----- | ------------------------------------------------------------------------------------------------------------------------------------------------ |
| 1     | Square shapes, sentence-case headings, readouts as plain muted text (no dot). The look only in the chrome. Set `data-intensity="1"` on `<html>`. |
| 2     | Caps display headings, Saira stat numerals, readout dots in their flag color.                                                                    |
| 3     | Mono ids and times, numbered section labels (`01 //`), `.live` pulse on a live readout.                                                          |
| 4     | Corner ticks (`.ticked`, one card per screen), plates for every status, timed lists drawn as timing rows (`.edge` flags), `.alert--hatch`.       |
| 5     | Signs become pit boards; chequer. Kiosk displays only (see Kiosk displays).                                                                      |

Pick by context: glanceable and shared goes high; daily and personal goes low.

## Kiosk displays

A wall or always-on screen (a family dashboard, a shop status board) isn't a web app people browse. It uses Cascadia's tokens, fonts and theme values but follows its own rules:

- Always Dusk: hard-code `data-theme="dark"`. No mode toggle.
- No header or tab-bar requirements; the layout is the display's own.
- Intensity 5 (chequer, pit boards at room scale) lives in the kiosk's own stylesheet, not in `cascadia.css`.
- Numerals read from across a room may use a wider condensed face, such as Barlow Condensed; Saira everywhere else.

Take the tokens and fonts; skip the app shell (header, tab bar, page head).

## Rules

### Always

- Load `cascadia.css` before the app's stylesheet; put `data-theme` on `<html>`.
- Review every screen in both modes before calling it done.
- At most one `.btn--primary` per view, for its main next step. Inline add forms, filters and section actions are `.btn--secondary`.
- Status through flags only: `.flag-*`, `.badge--*`, `.alert--*`.
- A tag is not a status. Categories, ecosystems, runtimes, types (BUNDLER, RUBY 3.4, MEETING) are neutral plates. A flag color on a plate means the thing is in that state.
- Read tokens (`--color-*`, `--flag-*`, `--chart-*`) in app CSS; never paste hex values that exist as tokens.
- Mono for ids, timestamps, counts and readouts; Saira for headings and big numbers; Inter for everything people read.
- Run `python3 tools/contrast.py` after any color change here; it must pass.
- Hide with the `hidden` attribute; Cascadia makes it beat any class that sets `display`. No inline `display: none`.
- Never edit `cascadia.css` in `node_modules` (or an app's copy). Override tokens in the app stylesheet; edits don't survive the next upgrade.

### Never

- `--app-mark` or `--app-block` outside the chrome and the map.
- Gold on a control or as a status.
- A chamfer, hatch or tick on anything interactive.
- Border radius (except radios).
- Uppercase body text or sentences.
- Flags as chart series colors.
- A second texture: the map is the only one.
- Setting `--app-accent` (or any legacy alias). Use `--app-mark` and `--app-block`.
- `transition: all`.

## Known limits

- `light-dark()` needs Chrome 123+, Safari 17.5+, Firefox 120+.
- `getComputedStyle(...).getPropertyValue("--color-text")` returns the raw `light-dark(...)` string. Read a resolved color from a real property instead (e.g. `getComputedStyle(el).color`).
- A relative `url()` inside a custom property resolves unpredictably; give `--app-map-image` an absolute path.
- The map is a CSS mask, and browsers fetch mask images with CORS: serve it from the app's own origin.

## Before this: Classic

Until December 2026 Cascadia had a second look, now retired: green nav, one accent color per app on buttons and links, rounded corners, Inter only, opt-in dark mode. Its files are at the git tag `v0-classic`. An app still on it keeps working from its own copy of the old `cascadia.css` until it migrates.
