# Store screenshot sizes & review notes

Sizes change; verify in App Store Connect / Play Console before final export. These are the working targets used successfully for DeviceKart-style listings (2025–2026).

## Apple App Store

| Slot | Pixels (W×H) | Notes |
|------|----------------|-------|
| iPhone (6.7" / Dynamic Island class) | **1206 × 2622** | Portrait; primary phone set |
| iPhone alternate (some 6.5" flows) | 1284 × 2778 | Use if Connect asks |
| iPad 13" | **2064 × 2752** | Portrait |
| iPad 12.9" legacy | 2048 × 2732 | Older slot |
| App Header | **3840 × 1646** | **Opaque RGB**, no alpha |
| Search Result / Open Graph style | **3840 × 2560** | **Opaque RGB** |

### Apple content rules that bite

- **2.3.10**: Screenshots must show the app on **iOS/iPadOS**. Android status bars, nav bars, or Play Store UI → rejection.
- Do not imply unavailable platforms or show other companies’ store branding.
- Header / Search creatives reject **transparency**.
- Prefer actual product UI over marketing-only slides with no app chrome.

## Google Play

| Slot | Pixels (W×H) | Notes |
|------|----------------|-------|
| Phone | **1080 × 1920** or **1080 × 2340** | 16:9 or taller; JPEG/PNG 24-bit |
| 7" tablet | 1200 × 1920 | Optional but helps |
| 10" tablet | 1600 × 2560 | Optional |
| Feature Graphic | **1024 × 500** | Required; no alpha |
| TV / Wear | skip unless shipping those form factors |

Play is more tolerant of Android chrome (obviously). Still avoid tiny text and competitor logos.

## Composition defaults

| Element | Guideline |
|---------|-----------|
| Title | ≤ 6 words, high contrast |
| Subtitle | ≤ 12 words |
| Device scale | ~55–65% of canvas height |
| Corner radius (phone content) | ~48–72px at 1206-wide |
| Bezel | 12–20px, near-black or brand dark |
| Shadow | soft, 40–60% opacity black blur |
| Side margin | ≥ 64px |
| Top text safe area | avoid Dynamic Island overlap |

## Capture viewports (Playwright)

| Target | Viewport CSS | Device scale |
|--------|--------------|--------------|
| iPhone compose source | 390 × 844 | 3 |
| Tall Android source | 360 × 800 | 3 |
| iPad source | 1024 × 1366 | 2 |

After capture, crop system UI if needed, then pass through `compose_store_shot.py`.

## Suggested carousel order (commerce / utilities)

1. Hero benefit (home)
2. Core action (search / scan / quiz)
3. Trust / price / offer
4. Progress / tracking
5. Wallet / payout / result
6. Secondary feature
7. Social proof or support (optional)

## Filename convention

```text
01-hero.png
02-search.png
03-offer.png
...
Header.png
SearchResult.png
FeatureGraphic.png
```

## Dependencies

```bash
pip install pillow
# optional capture
npm i -D playwright && npx playwright install chromium
```
