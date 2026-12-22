# E-M1 Mark II — em12-firmware v1.6.0 D13 with English labels

**Date:** 2026-12-22  
**Camera:** Olympus OM-D E-M1 Mark II (E125), firmware 3.7.0 only  
**Source:** [jinl1874/em12-firmware v1.6.0](https://github.com/jinl1874/em12-firmware/releases/tag/v1.6.0) — the stable D13 image released 2026-12-22

**Flash file:** `E125_v1.6.0_D13_English.BIN` (same body as the v1.6.0 D13 release, with the
new Chinese menu strings replaced by English in place).

```
source  E125_v1.6.0_D13.BIN        d5ca2cb0edf053d66963d7cbeb72fb56ea7124401d0d601505dc015455cb66fc
result  E125_v1.6.0_D13_English.BIN d2c82f0b165ec75d0f9c2c2a97e6a4418443d4320c075f640b96180bbe038c78
```

## What this is

This is **em12-firmware v1.6.0 stable D13**, not the older em1II-final-mod. It contains
em12's full video feature set:

- 4K UHD 160 Mbps option (Video Menu → Specification Settings → 4K Bit Rate; resets to
  100 Mbps at power-on)
- Shutter speed / shutter angle mode (Video Menu → Specification Settings)
- ISO / EI switch; EI display values; optional ISO L64/L100/25600
- video Picture Mode additions: OM-Cinema 1, OM-Cinema 2 (and the stock Flat / OM-Log400)
- D2 dark-red night-vision display
- custom AF sets, focus scale, AF-ON assignment
- records beyond 29 min (9 h software ceiling), red recording frame
- plus em12's stills side: XPAN 65:24, 12-zone colour wheel, looks, electronic shutter
  sounds, digital crop, and more (see the v1.6.0 release notes)

The only change from D13 is translations of UI labels that the English camera language
was showing as runs of `a` (missing CJK glyphs). Menu structure, setting values, code
paths and all video behaviour are untouched.

## English labels

The v1.6.0 source does not publish its build scripts, so the translations were done
directly on UTF-16LE string slots in the two decoded OE blocks (block 0 main code and
block 1 resource), then both block checksums were recomputed. 109 string occurrences
were replaced (about 1518 raw bytes changed, 315 diff runs). No string was moved and
no pointer was changed.

Examples (see `preview-specification-settings.png`):

| Chinese label shown in D13 English mode | Now shown as |
|---|---|
| `aaaa/aaaa` (Shutter speed/angle switch) | `Speed/Ang` |
| `ISO/Elaa` | `ISO/EI` |
| `4K aa` | `4K BR` |
| `aaJPEGaaaaaaaaa` | `JPEG NR/sharp` |
| `aaaaaaa1`–`aaaaaaa5` | `AF Set 1`–`AF Set 5` |
| `aaaaa` e-shutter sound row | `Beep` |
| `@A12A@视模式` (night vision) | `Night vis` |

The original Chinese slots are very short, so the English is necessarily abbreviated
(`4K BR`, `Speed/Ang`, `JPEG NR/sharp`, `D-Crop`, `Hue`…). Help strings were shortened to
fit their original slots. If you want longer prose labels, the strings have to be moved
to free space and the UI descriptors repointed — more work.

Known leftover: on the C1 page the electronic-shutter-sound row now reads `Beep`, but
its current value still renders as a single `a` (a one-character on/off value string
we could not identify in the shared Chinese table). It does not affect the setting
itself. The stock single-character on/off values `关`/`開` and level values `低/中/高`
were also mapped where they occurred in short slots (`No`, `On`, `Lo`, `Md`, `Hi`).

## Files and rebuild

| file | purpose |
|---|---|
| `E125_v1.6.0_D13_English.BIN` | flashable image |
| `E125_v1.6.0_D13_original.BIN` | untouched D13 source (hash above) |
| `E125_v1.6.0_D13_English.patch.json` | delta patch from source → English (delta from D13 only; separate from the v2-mod patch format use) |
| `make_english.py` | reproduces the English image from the source binary |
| `preview-specification-settings.png` | emulator preview of the translated video settings page |

```
cd deliverables/em12-v1.6.0-english-20261222
python3 make_english.py E125_v1.6.0_D13_original.BIN /tmp/out.bin
```
The script imports `em12-firmware/scripts/pm8/build.py` for the OE unpack/repack helpers.

## Verification

- emu boot (`om-emu`, E125, `--lang en --no-card`): passed, no CPU faults.
- Video Menu → Specification Settings after the change reads
  `Speed/Ang  Spd`, `ISO/EI  ISO`, `4K BR  100 Mbps` (screenshot).
- D1 page now reads `JPEG NR/sharp  Off` instead of the `aaJPEG…` string.
- The untouched D13 source fails the same way in this om-emu build when a card is
  present (`S-CARD: dcf number … FILECLBK`); the emulator test therefore used
  `--no-card`. That is not caused by this edit.
- Not tested on a real camera here. The D13 release itself is described by its author
  as an initial camera-tested build; treat new features with care.

## How to flash

Same as before: camera off, SD card slot 1, copy this file to `DCOLYMP/E1259999.BIN`
(no other file in DCOLYMP), hold **OK** and switch on, confirm, wait for completion,
power off/on, then delete the file. Keep the official 3.7.0 BIN for recovery.

## On replacing the film looks with M-Film LUTs

Short answer: possible only as an approximation, not as a true `.cube` import.
The em12 `LOOK` engine is the 12-bin Stage13 colour record (24× int16: hue + light per
bin), not a 33³ 3D LUT engine. The project has `fit_cube_look.py` that fitted a `.cube`
to a record (used for the Q-LUT slot 8). To use M-Film looks you would fit selected
M-Film cubes (Portra 400, Ektar, Superia, Velvia, HP5, Tri-X … from
`mfilm-luts/cube-srgb/`) into 24-value records, then replace the look records and names
in a future build. The fit is approximate; M-Film's LUTs are colour-only (no grain,
halation, vignette, scanner exposure) and B&W looks may fit poorly. Licences
(Pat David/spektrafilm CC BY-SA 4.0) require credit/share-alike for derived tables.
Not done in this build.
