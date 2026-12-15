"""Check Cascadia color pairs against WCAG 2.x contrast.

Reads token values straight from cascadia.css (light-dark() pairs), then
checks every pairing that matters in both modes (Dawn and Dusk), including each app's
tint, mark and block. Exits non-zero if any required pair fails.

Usage:
  python3 tools/contrast.py                 # report failures and warnings
  python3 tools/contrast.py --all           # every pair with its ratio
  python3 tools/contrast.py --app NAME MARK BLOCK TINT_DAWN TINT_DUSK [--app ...]
                                            # also check an app's identity (values
                                            # from its theme); repeatable

Example:
  python3 tools/contrast.py --app trail '#6fd6c8' '#3bb3a3' '#f1f7f6' '#0a1010'
"""
import argparse
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
CSS = (ROOT / "cascadia.css").read_text()

# name: (mark on chrome, block behind black nav text, tint Dawn, tint Dusk).
# The default identity is always checked; apps come from --app.
DEFAULT_APP = {"default": ("#f2f4f7", "#a1a8b2", "#f5f6f8", "#0d0f12")}
HEX = re.compile(r"#[0-9a-fA-F]{6}")

TEXT, LARGE, UI = 4.5, 3.0, 3.0


def tokens():
    out = {}
    for name, val in re.findall(r"(--[\w-]+):\s*([^;]+);", CSS):
        val = val.strip()
        m = re.fullmatch(r"light-dark\((#[0-9a-fA-F]{6}),\s*(#[0-9a-fA-F]{6})\)", val)
        if m:
            out.setdefault(name, (m[1], m[2]))
        elif re.fullmatch(r"#[0-9a-fA-F]{6}", val):
            out.setdefault(name, (val, val))
    return out


def lum(hexc):
    r, g, b = (int(hexc[i:i + 2], 16) / 255 for i in (1, 3, 5))
    f = lambda c: c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)


def ratio(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def main():
    ap = argparse.ArgumentParser(description="Check Cascadia color pairs against WCAG contrast.")
    ap.add_argument("--all", action="store_true", help="print every pair with its ratio")
    ap.add_argument("--app", nargs=5, action="append", default=[],
                    metavar=("NAME", "MARK", "BLOCK", "TINT_DAWN", "TINT_DUSK"),
                    help="an app identity to check as well; repeatable")
    args = ap.parse_args()
    show_all = args.all
    APPS = dict(DEFAULT_APP)
    for name, *colors in args.app:
        bad = [c for c in colors if not HEX.fullmatch(c)]
        if bad:
            ap.error(f"--app {name}: colors must be #rrggbb, got {' '.join(bad)}")
        APPS[name] = tuple(c.lower() for c in colors)
    T = tokens()
    t = lambda name, mode: T[name][0 if mode == "light" else 1]
    checks = []  # (label, fg, bg, min, required)

    for mode in ("light", "dark"):
        surfaces = [("surface", t("--color-surface", mode)), ("surface-alt", t("--color-surface-alt", mode))]
        surfaces += [(f"bg:{app}", tints[2 if mode == "light" else 3]) for app, tints in APPS.items()]
        for sname, sv in surfaces:
            for tok in ("--color-text", "--color-text-secondary", "--color-text-muted", "--color-highlight",
                        "--color-destructive-fg", "--flag-red", "--flag-yellow", "--flag-green", "--flag-blue",
                        "--flag-purple", "--flag-gray"):
                checks.append((f"{mode} {tok} on {sname}", t(tok, mode), sv, TEXT, True))
            for tok in ("--color-focus", "--color-action"):
                checks.append((f"{mode} {tok} vs {sname}", t(tok, mode), sv, UI, True))
            # Thin status marks (.edge, stat bar, callout edge, progress) draw in --flag-line
            for f in ("red", "yellow", "green", "blue", "purple", "gray"):
                checks.append((f"{mode} {f} line vs {sname}", t(f"--flag-{f}-line", mode), sv, UI, True))
            if sname == "surface":
                for k in range(1, 6):
                    checks.append((f"{mode} --chart-{k} on surface", t(f"--chart-{k}", mode), sv, UI, True))
                checks.append((f"{mode} --chart-muted on surface", t("--chart-muted", mode), sv, UI, True))
                checks.append((f"{mode} input border on surface", t("--color-border-input", mode), sv, UI, True))
        checks.append((f"{mode} on-action on action", t("--color-on-action", mode), t("--color-action", mode), TEXT, True))
        checks.append((f"{mode} on-action on action-hover", t("--color-on-action", mode), t("--color-action-hover", mode), TEXT, True))
        checks.append((f"{mode} white on destructive", "#ffffff", t("--color-destructive", mode), TEXT, True))
        for f in ("red", "green", "blue", "purple", "gray"):
            checks.append((f"{mode} white on --flag-{f}-fill", "#ffffff", t(f"--flag-{f}-fill", mode), TEXT, True))
        checks.append((f"{mode} ink on --flag-yellow-fill", "#15181c", t("--flag-yellow-fill", mode), TEXT, True))
        checks.append((f"{mode} green switch vs surface", t("--flag-green-fill", mode), t("--color-surface", mode), UI, True))

    # Chrome is dark in both modes (Dawn and Dusk), so these use the dark values.
    chrome = t("--color-chrome", "dark")
    checks.append(("chrome nav text", t("--color-text-muted", "dark"), chrome, TEXT, True))
    for app, (mark, block, *_rest) in APPS.items():
        checks.append((f"chrome {app} wordmark", mark, chrome, LARGE, True))
        checks.append((f"chrome {app} black on active tab", "#000000", block, TEXT, True))

    fails = warns = 0
    for label, fg, bg, need, required in checks:
        r = ratio(fg, bg)
        ok = r >= need
        if not ok:
            if required:
                fails += 1
            else:
                warns += 1
        if show_all or not ok:
            tag = "ok  " if ok else ("FAIL" if required else "warn")
            print(f"{tag} {r:5.2f} (min {need}) {label}  {fg} on {bg}")
    print(f"\n{len(checks)} pairs, {fails} failing, {warns} warnings")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
