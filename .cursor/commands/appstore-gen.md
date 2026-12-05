---
description: Generate App Store iPhone/iPad screenshots + Header + Search Result from the app theme
---

# /appstore-gen

Generate **Apple App Store** listing assets for the **current app project**.

## You must

1. Read this repo’s `AGENTS.md`, `SKILL.md`, and `reference.md`.
2. Find the app project root (user workspace).
3. Detect theme colors:

```bash
python <store-screenshot-generator>/scripts/detect_theme.py <app-root> --json
```

Use `bg` and `accent` for every compose call.

4. Create `<app-root>/Store-Assets/{captures,composed/ios-iphone,composed/ios-ipad,composed/creatives}/`.
5. Capture **real** app screens suitable for **iOS** (Expo web iPhone viewport, iOS Simulator, or crops with Android chrome removed).
6. Compose iPhone screenshots:

- Size: **1206×2622**
- `--device iphone`
- Theme `--bg` / `--accent`
- **No Android status bar / nav bar** (Guideline 2.3.10)

```bash
python <repo>/scripts/compose_store_shot.py \
  --capture Store-Assets/captures/01-home.png \
  --out Store-Assets/composed/ios-iphone/01-home.png \
  --size 1206x2622 \
  --title "…" \
  --subtitle "…" \
  --bg "$BG" \
  --accent "$ACCENT" \
  --device iphone
```

7. Compose iPad screenshots (**2064×2752**, `--device ipad`) — at least 3–6 slides.
8. Compose creatives (opaque RGB only):

```bash
python <repo>/scripts/compose_creative.py \
  --type header \
  --out Store-Assets/composed/creatives/Header.png \
  --title "$APP_NAME" \
  --subtitle "$TAGLINE" \
  --capture Store-Assets/captures/01-home.png \
  --bg "$BG" \
  --accent "$ACCENT"

python <repo>/scripts/compose_creative.py \
  --type search \
  --out Store-Assets/composed/creatives/SearchResult.png \
  --title "$APP_NAME" \
  --subtitle "$TAGLINE" \
  --bg "$BG" \
  --accent "$ACCENT"
```

9. Write `Store-Assets/README.md` with App Store Connect slot mapping.
10. Summarize: theme hex, paths, 2.3.10 compliance notes.

## Do not

- Reuse raw Android `adb` shots with Material/Android chrome in iPhone/iPad slots
- Invent fake app UI as “screenshots”
- Export Header / Search with transparency
- Ignore detected app theme colors
