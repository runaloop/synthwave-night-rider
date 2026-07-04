# Synthwave Night Rider

A synthwave dot-matrix watch face for the Garmin Forerunner 970
(Connect IQ / Monkey C).

Free and open source: use it however you like, for any purpose —
no trials, no unlock codes, no hidden payments. See [License](#license).

<p align="center">
  <img src="screenshots/watchface.png" width="360" alt="Synthwave Night Rider watch face"/>
</p>

## Features

- Big HH:MM clock in a generated LED dot-matrix font with a vertical
  pink-to-turquoise gradient
- 60-dot gradient tick ring around the bezel
- Data fields: steps, heart rate, date + weekday, active calories,
  battery, sunset time, alarm status
- "Frost" gradient on the field numbers, magenta weekday accent
- Icon pills (Lucide icons) with gradient outlines
- Active calories read from the CALORIES complication, with a
  resting-burn model as fallback
- Sunset from the SUNSET complication (no GPS fix needed), with an
  on-device solar calculation as fallback
- Tap any field to open its glance (steps, HR, calendar, calories,
  battery, sunset)
- AMOLED low-power mode keeps the screen dark

## Project layout

```
manifest.xml          target device + app metadata
monkey.jungle         build config
source/               Monkey C (app, watch face view, tap delegate, sun calc)
resources/
  fonts/              generated dot-matrix bitmap font (.png + .fnt)
  drawables/          launcher icon + field icons
  strings/            UI strings
tools/gen_font.py     regenerates the dot-matrix clock font
tools/gen_icons.py    downloads + tints the Lucide field icons
tools/preview.py      off-simulator layout preview -> screenshots/
tools/mtp_push.py     pushes a build to the watch over MTP (libmtp)
build.sh              build / run / deploy / package helper
screenshots/          rendered preview of the face
```

## Build & run

Requires the Connect IQ SDK (install via the SDK Manager, "Set as current",
and download the Forerunner 970 device).

```bash
./build.sh key      # once: create a developer signing key
./build.sh run      # compile + launch in the simulator
./build.sh package  # build a .iq / .prg for sideloading
```

## Install on the watch

With the watch plugged in over USB:

```bash
./build.sh deploy   # release build + push over MTP (needs `brew install libmtp`)
```

Then pick the face in the watch face list. Alternatively, copy
`bin/SynthwaveNightRider.prg` to `GARMIN/APPS/` on the device manually.

## Regenerate assets

```bash
python3 tools/gen_font.py    # clock font -> resources/fonts/dot_large.{png,fnt}
python3 tools/gen_icons.py   # field icons -> resources/drawables/ic_*.png (needs network)
python3 tools/preview.py     # preview render -> screenshots/watchface.png
```

The clock font is built from centerline glyph paths stamped with a round pen
and sampled onto an LED lattice (tune stroke thickness / lattice resolution
near the top of `gen_font.py`).

## Credits

- Field icons: [Lucide](https://lucide.dev) (ISC licence), tinted to the
  face's accent colours.

## License

[MIT](LICENSE). Anyone can use, copy, modify and redistribute this watch
face for any purpose, commercial or not. The whole face is fully functional
as-is — there is no trial period, no paid unlock and no data collection.
