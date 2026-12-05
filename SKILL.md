---
name: store-screenshot-generator
description: >-
  Generates App Store and Google Play listing screenshots and creatives from
  real app captures, auto-detecting the app color theme (bg/accent), then
  composing marketing frames via PIL. Use for /playstore-gen, /appstore-gen,
  Play Store screenshots, App Store screenshots, Feature Graphic, Header,
  Search Result, or App Review 2.3.10 screenshot fixes.
---

# Store Screenshot Generator (App Store + Play Store)

Reusable workflow for production-quality store screenshots across projects.
**Real app UI + theme-matched marketing composition** — not AI-invented fake screens.

For agent orchestration (slash commands, theme detect, QA), follow **[`AGENTS.md`](AGENTS.md)** first.

## Slash commands

| Command | Output |
|---------|--------|
| `/playstore-gen` | Android phone frames + Feature Graphic |
| `/appstore-gen` | iPhone + iPad frames + Header + Search Result |

Command specs: [`.cursor/commands/`](.cursor/commands/)

## When to use

- App Store / Play Store listing screenshots
- App Store Header (3840×1646) and Search Result (3840×2560)
- Play Store Feature Graphic (1024×500)
- Fixing **Guideline 2.3.10** (non-iOS chrome, Android status bars)
- Any project where the user pastes this GitHub repo and asks for store art

## Hard rules

1. **Capture real screens** from the running app. Do **not** invent product UI with image generators.
2. **Always detect theme colors** with `scripts/detect_theme.py` and pass `--bg` / `--accent` into compose scripts (user overrides win).
3. **AI image gen is allowed only for:** abstract backgrounds, brand-free category icons.
4. **Never ship Android chrome** inside iOS screenshot slots.
5. **Never show competing store / platform brands** when that risks 2.3.10.
6. Output **opaque RGB PNG** (no alpha) for Header / Search / Feature Graphic.
7. Match **exact pixel sizes** in [`reference.md`](reference.md).
8. **One story per slide**: large title (≤6 words), short subtitle, one device frame.

## Pipeline

### 1. Theme + plan

```bash
python scripts/detect_theme.py <app-root> --json
```

Create `Store-Assets/` under the app root (see `AGENTS.md`).

### 2. Capture real UI

Expo web + Playwright, simulator, or `adb screencap` → `Store-Assets/captures/`.

### 3. Compose

```bash
python scripts/compose_store_shot.py \
  --capture Store-Assets/captures/01-home.png \
  --out Store-Assets/composed/ios-iphone/01-home.png \
  --size 1206x2622 \
  --title "Sell in minutes" \
  --subtitle "Get an instant offer for your phone" \
  --bg "$BG" \
  --accent "$ACCENT" \
  --device iphone
```

```bash
python scripts/compose_creative.py \
  --type header \
  --out Store-Assets/composed/creatives/Header.png \
  --title "AppName" \
  --subtitle "Tagline" \
  --capture Store-Assets/captures/01-home.png \
  --bg "$BG" \
  --accent "$ACCENT"
```

### 4. QA

See checklist in `AGENTS.md`. Confirm theme hex matches the app.

## Additional resources

- Agent playbook: [`AGENTS.md`](AGENTS.md)
- Sizes / review: [`reference.md`](reference.md)
- Examples: [`examples.md`](examples.md)
- Scripts: [`scripts/`](scripts/)
