# Store Screenshot Generator

Agent-ready toolkit that generates **Google Play** and **App Store** listing screenshots from your real app UI, framed in **your app’s color theme**.

Give any coding agent this repo, then run:

| Command | What it builds |
|---------|----------------|
| `/playstore-gen` | Play phone screenshots + Feature Graphic (1024×500) |
| `/appstore-gen` | iPhone + iPad screenshots + Header + Search Result |

## Quick start for agents

1. Clone or `@`-mention this repo next to the app project.
2. Read [`AGENTS.md`](AGENTS.md) (source of truth).
3. When the user runs `/playstore-gen` or `/appstore-gen`, follow that command file under [`.cursor/commands/`](.cursor/commands/).
4. Auto-detect theme colors with:

```bash
python scripts/detect_theme.py /path/to/app
```

5. Capture real screens → compose with `scripts/compose_*.py` using detected `--bg` / `--accent`.

## Install

```bash
pip install -r requirements.txt
```

## Manual compose example

```bash
python scripts/detect_theme.py ../MyApp --json > /tmp/theme.json

python scripts/compose_store_shot.py \
  --capture Store-Assets/captures/01-home.png \
  --out Store-Assets/composed/android-phone/01-home.png \
  --size 1080x2340 \
  --title "Sell in minutes" \
  --subtitle "Get an instant offer" \
  --bg "#0B1B33" \
  --accent "#00C2A8" \
  --device android
```

## Layout

```text
AGENTS.md                 # Full agent playbook (read this first)
SKILL.md                  # Cursor skill definition
reference.md              # Exact pixel sizes + review rules
examples.md               # Copy-paste recipes
.cursor/commands/
  playstore-gen.md        # /playstore-gen
  appstore-gen.md         # /appstore-gen
scripts/
  detect_theme.py         # Infer bg/accent from app theme files
  compose_store_shot.py   # Framed listing screenshots
  compose_creative.py     # Header / Search / Feature Graphic
```

## Rules that matter

- **Real captures only** for app UI (Expo web / simulator / device). Do not invent fake screens.
- Screenshots follow the **app color theme** (auto-detected, then overridable).
- App Store slots must **not** show Android chrome (Guideline 2.3.10).
- Header / Search / Feature Graphic must be **opaque RGB PNG**.

## License

MIT
