# PENTO VEHICLES v1.0.0 — App Store build

- 100 vehicle types (45 land / 15 rail / 15 air / 15 sea / 10 space) and 515 boards: 500 vehicle boards (5 levels each) plus 15 pure-pentomino boards of 60 cells (12 pieces, each used once).
- Existing stage data, stage IDs, localStorage key and completion records remain compatible with v0.2.1 (the 21 original shapes are byte-identical).
- **Free / PRO boundary (v1.0.0)** — each vehicle's five boards are grouped into three tiers:
  - **Beginner** (EASY, NORMAL): free.
  - **Intermediate** (HARD, EXPERT): free once both Beginner boards of that vehicle are cleared. Progress is shown on the difficulty screen (初級 n/2).
  - **Advanced** (MASTER): PRO only.
  The rules live in `progression.js` and are unit-tested for all 100 vehicles; PRO also opens Intermediate immediately.
- **PRO — one-time purchase ¥200** (`jp.signlink.PentoVehicles.pro`, non-consumable): all 100 Advanced (MASTER) boards, Intermediate right away, no ads and no further charges. The vehicle book and its photos stay free to browse; clearing HARD or an Advanced board adds that vehicle's photo to the Collection and brings it into the park. Buy and Restore purchases are on the PRO screen and in Settings; the price is read from StoreKit 2 and only falls back to a per-language display price before Apple answers (`progression.js` → `PRO_PRICE_FALLBACK`, ¥200 Japan).
- **StoreKit 2 on iOS**: `ios/App/App/AppDelegate.swift` registers a local Capacitor plugin (`StoreKitPlugin`) with getProducts / entitlement / purchase / restore; verified, non-revoked transactions only. The JS side is `pro.js`. The browser build runs the same screens in preview mode (a local unlock, never a charge); a native build without the plugin stays locked.
- **12 languages**: Japanese, English, Simplified Chinese, Traditional Chinese, Korean, Spanish, Portuguese, French, German, Italian, Thai and Indonesian UI (`locales.js`, keyed by the English string; tests check every key in every language). Vehicle names and their two educational sentences ship in Japanese and English, as in PENTO ATLAS.
- **Trademark check**: `data.js` uses common nouns only (乗用車 / Passenger car, 消防車 / Fire engine, 高速鉄道車両 / High-speed train, …). `node test.cjs` fails if any known vehicle/manufacturer brand appears in a name or description.
- Comprehensive encyclopedia data (size, speed, power, history) is still future work.
- **3D vehicle park (v0.4.0)**: one seaside town with seven districts (downtown, homes, works, station, harbour, airport, spaceport), built with the bundled Three.js r149; vehicles stay the app's cut-outs as billboards and each plays its work once (drive, stop, emergency, build, depart, sail, take off, launch). Save data, board data and the park unlock rule (any clear) are unchanged. See `PARK_DESIGN.md`.
- Vehicle park per-vehicle sound is still a single tone; district ambience remains future work.
- The published App Store version is `1.0.0`, so the next TestFlight build needs `1.0.1` (or the next version), and the version line in Settings must be updated then.
- All vehicle images are AI-generated reference depictions, not photographs of real products. Trademark/accuracy review by a person is still outstanding (`IMAGE_LEDGER.md`).
- Existing DOG, CATS and ATLAS source trees untouched.
