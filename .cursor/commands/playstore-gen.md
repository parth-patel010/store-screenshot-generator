---
description: Generate Google Play Store screenshots + Feature Graphic from the app theme
---

# /playstore-gen

Generate **Google Play** listing assets for the **current app project**.

## You must

1. Read this repo’s `AGENTS.md`, `SKILL.md`, and `reference.md` (resolve path from wherever this toolkit is cloned or referenced).
2. Find the app project root (user workspace).
3. Detect theme colors:

```bash
python <store-screenshot-generator>/scripts/detect_theme.py <app-root> --json
```

Use `bg` and `accent` for every compose call. Prefer detected `app_name` / `tagline` for Feature Graphic copy unless the user supplied text.

4. Create `<app-root>/Store-Assets/{captures,composed/android-phone,composed/creatives}/`.
5. Capture **real** app screens (Expo web / emulator / device) for 5–7 key flows → `captures/`.
6. Compose Play phone screenshots:

- Size: **1080×2340** (fallback 1080×1920)
- `--device android`
- Brand `--bg` / `--accent` from theme detection
- Benefit titles, not raw screen names

```bash
python <repo>/scripts/compose_store_shot.py \
  --capture Store-Assets/captures/01-home.png \
  --out Store-Assets/composed/android-phone/01-home.png \
  --size 1080x2340 \
  --title "…" \
  --subtitle "…" \
  --bg "$BG" \
  --accent "$ACCENT" \
  --device android
```

7. Compose Feature Graphic **1024×500**, opaque RGB:

```bash
python <repo>/scripts/compose_creative.py \
  --type feature \
  --out Store-Assets/composed/creatives/FeatureGraphic.png \
  --title "$APP_NAME" \
  --subtitle "$TAGLINE" \
  --capture Store-Assets/captures/01-home.png \
  --bg "$BG" \
  --accent "$ACCENT"
```

8. Write `Store-Assets/README.md` listing files + Play Console upload slots.
9. Summarize: theme hex used, file paths, any screens skipped.

## Do not

- Invent fake app UI with image generators
- Ignore the app theme / use generic purple defaults when detection succeeded
- Produce App Store-only sizes unless the user also asked for `/appstore-gen`
