# AGENTS.md — Store Screenshot Generator

Instructions for any coding agent (Cursor, Claude Code, Copilot, etc.).

When this repository is provided and the user runs **`/playstore-gen`** or **`/appstore-gen`** (or asks for Play Store / App Store screenshots), follow this playbook end-to-end.

## Mission

Produce store-ready marketing screenshots for the **current app project** (the workspace the user is working in — not this toolkit alone):

1. Detect the app’s **color theme**
2. Capture **real** app screens
3. Compose framed PNGs at **exact store sizes**
4. Write outputs under the app’s `Store-Assets/` folder

## Slash commands

| User says | Follow |
|-----------|--------|
| `/playstore-gen` | [`.cursor/commands/playstore-gen.md`](.cursor/commands/playstore-gen.md) |
| `/appstore-gen` | [`.cursor/commands/appstore-gen.md`](.cursor/commands/appstore-gen.md) |
| Both / “store screenshots” | Run both command flows (theme detect once) |

Also load [`SKILL.md`](SKILL.md) and [`reference.md`](reference.md).

## Step 0 — Locate the app project

- Prefer the user’s open workspace / git root that contains the mobile or web app.
- If this toolkit is cloned inside the app (e.g. `vendor/store-screenshot-generator`), treat the parent app as the target.
- If only this repo is open, ask which app path to generate for — then continue.

## Step 1 — Detect theme colors (required)

Always run theme detection before composing:

```bash
python <this-repo>/scripts/detect_theme.py <app-root> --json
```

Use returned:

- `bg` → marketing background (`--bg`)
- `accent` → underline / highlights (`--accent`)
- `primary` → optional alternate
- `app_name` → titles for creatives
- `tagline` → subtitle fallback

**Override:** if the user specifies colors, those win.

**Fallback:** if detection finds nothing, use `#0B1B33` bg and `#00C2A8` accent, and note it in the summary.

Theme sources the script scans (and you may deepen manually):

- `app.json` / `app.config.*` → `expo.splash.backgroundColor`, `primaryColor`
- `src/theme*`, `constants/Colors*`, `theme/colors*`
- CSS / Tailwind (`--primary`, `--background`, brand hex literals)
- `tailwind.config.*`
- Logo-adjacent brand files

Compose screens **in the app’s palette**, not a generic purple/AI default.

## Step 2 — Plan 5–7 screens

From navigation / tabs / README, pick flows that sell the product (home, core action, result, trust, wallet/settings). Write benefit titles (≤6 words) + short subtitles.

Create:

```text
<app-root>/Store-Assets/
  captures/
  composed/
    ios-iphone/
    ios-ipad/
    android-phone/
    creatives/
  README.md
```

## Step 3 — Capture real UI

Do **not** invent the product UI with image generators.

Preferred order:

1. Expo / RN web + Playwright phone viewport
2. iOS Simulator / Android emulator screenshots
3. Physical device (`adb screencap`)

Save to `Store-Assets/captures/01-….png`, etc. Use demo data only (no real PII).

For **App Store** targets: no Android status/nav bars in the final crop (Guideline 2.3.10).

## Step 4 — Compose

```bash
REPO=<path-to-this-repo>
pip install -r "$REPO/requirements.txt"

# Example phone frame
python "$REPO/scripts/compose_store_shot.py" \
  --capture Store-Assets/captures/01-home.png \
  --out Store-Assets/composed/<slot>/01-home.png \
  --size <WxH> \
  --title "…" \
  --subtitle "…" \
  --bg "$BG" \
  --accent "$ACCENT" \
  --device iphone|android|ipad
```

Sizes — see [`reference.md`](reference.md):

| Target | Size | Device flag |
|--------|------|-------------|
| Play phone | 1080×2340 (or 1080×1920) | `android` |
| App Store iPhone | 1206×2622 | `iphone` |
| App Store iPad | 2064×2752 | `ipad` |
| Play Feature Graphic | 1024×500 | `compose_creative.py --type feature` |
| App Header | 3840×1646 | `--type header` |
| Search Result | 3840×2560 | `--type search` |

All creatives: **opaque RGB PNG**.

## Step 5 — QA + report

Checklist:

- [ ] Exact dimensions
- [ ] Theme colors match the app
- [ ] No transparency on Header / Search / Feature Graphic
- [ ] No Android chrome in iOS slots
- [ ] No competitor / other-store branding
- [ ] Readable at ~25% zoom

Tell the user the output folder path and which Console / Connect slots to upload.

## Hard rules

1. Real captures for app UI; AI only for abstract backgrounds or brand-free icons.
2. Theme-driven colors every run.
3. Never put Android chrome in App Store screenshots.
4. Never ship transparent Header / Search / Feature Graphic.
5. One story per slide; no clutter badges on the glass.

## When something is missing

| Blocker | Action |
|---------|--------|
| App won’t run | Capture from simulator build or ask for existing screen PNGs |
| No theme files | Infer from logo / splash; confirm hex with user if unsure |
| Only Android captures for iOS job | Re-capture or strip Android chrome before compose |
