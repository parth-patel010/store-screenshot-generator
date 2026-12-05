# Examples

## Give this repo to any agent

```text
Use https://github.com/parth-patel010/store-screenshot-generator
Read AGENTS.md, then run /playstore-gen for my app.
```

Or:

```text
/appstore-gen
```

## Theme detection

```bash
python scripts/detect_theme.py ../MyApp --json
```

Example output:

```json
{
  "app_name": "DeviceKart",
  "tagline": "Sell your phone",
  "bg": "#0B1B33",
  "accent": "#00C2A8",
  "primary": "#0B5FFF",
  "fallback_used": false
}
```

## Play Store set

```bash
REPO=.
BG="#0B1B33"
ACCENT="#00C2A8"

python "$REPO/scripts/compose_store_shot.py" \
  --capture Store-Assets/captures/01-home.png \
  --out Store-Assets/composed/android-phone/01-home.png \
  --size 1080x2340 \
  --title "Sell in minutes" \
  --subtitle "Instant offer for your phone" \
  --bg "$BG" \
  --accent "$ACCENT" \
  --device android

python "$REPO/scripts/compose_creative.py" \
  --type feature \
  --out Store-Assets/composed/creatives/FeatureGraphic.png \
  --title "MyApp" \
  --subtitle "One clear benefit" \
  --capture Store-Assets/captures/01-home.png \
  --bg "$BG" \
  --accent "$ACCENT"
```

## App Store set

```bash
python "$REPO/scripts/compose_store_shot.py" \
  --capture Store-Assets/captures/01-home.png \
  --out Store-Assets/composed/ios-iphone/01-home.png \
  --size 1206x2622 \
  --title "Sell in minutes" \
  --subtitle "Instant offer for your phone" \
  --bg "$BG" \
  --accent "$ACCENT" \
  --device iphone

python "$REPO/scripts/compose_creative.py" \
  --type header \
  --out Store-Assets/composed/creatives/Header.png \
  --title "MyApp" \
  --subtitle "Short tagline" \
  --capture Store-Assets/captures/01-home.png \
  --bg "$BG" \
  --accent "$ACCENT"

python "$REPO/scripts/compose_creative.py" \
  --type search \
  --out Store-Assets/composed/creatives/SearchResult.png \
  --title "MyApp" \
  --subtitle "Short tagline" \
  --bg "$BG" \
  --accent "$ACCENT"
```
