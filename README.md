# Olympus OM-D E-M1 Mark II firmware hack

Personal research builds for the **Olympus OM-D E-M1 Mark II (E125)** on
firmware **3.7.0**. This is an unsupported hobby project. Modified firmware can
brick the camera or cause data loss — keep an official 3.7.0 backup and an SD
card with it, and do not flash while the battery is low.

All builds are 93,050,944-byte images for `DCOLYMP/E1259999.BIN` on an SD card.
Flash: camera off, card in slot 1, hold **OK** and power on, confirm, wait for
completion, power-cycle, then delete the file from the card.

## Builds

| Build | File | SHA-256 | Status |
|---|---|---|---|
| **v2 + red recording frame** | `builds/em1ii-v2-tally-fixed-20261222/E1259999.BIN` | `912b708f68381f189a7431a523a18d6645f24553ba13898cf5cb1764ceab21c8` | **Camera-confirmed** (2026-12-22) |
| em12 v1.6.0 D13, English labels | `builds/em12-v1.6.0-english-20261222/E125_v1.6.0_D13_English.BIN` | `d2c82f0b165ec75d0f9c2c2a97e6a4418443d4320c075f640b96180bbe038c78` | Experimental — had a C-AF/overlay issue |
| v2 + V11 e-shutter sounds | `builds/em1ii-v2-tally-v11-20261222/E1259999.BIN` | `5e48f058de48a2e50dd50b9d9e94b753ac2fd671950207219101a74c2aeef5a3` | Emulator-tested partial; its base has the old, non-working tally code |

### 1. v2 + red recording frame — the recommended build

Base: [em1II-final-mod](https://github.com/Rezurmas/em1ii-final-mod) **v2**
(commit `f1c5d98`), plus a thin red border drawn automatically while a movie is
being recorded. No menu toggle; the frame is visual only and disappears when
recording stops.

The v2 base also has: ISO-Auto upper limit 12800/25600 and default 64–160,
select up to 1000 pictures, Fn2 from–to range, Sleep 15/30 s, Auto Power Off
1 min, 9 h movie limit, `_` in filenames, arrow-key button functions, and
trash = B-Fn1.

The tally was ported from em12-firmware v1.5.1's two-part `frame()` + `detail()`
implementation. The first attempt (`45b6cfdd…`, not in this repo) omitted
`detail()` and did not draw; this one is correct and was confirmed on the camera
by the owner after flashing.

Details: `builds/em1ii-v2-tally-fixed-20261222/README.md` ·
`builds/em1ii-v2-tally-fixed-20261222/build_tally_fixed.py`.

### 2. em12-firmware v1.6.0 D13 with English labels — experimental

Based on [jinl1874/em12-firmware v1.6.0](https://github.com/jinl1874/em12-firmware/releases/tag/v1.6.0).
It carries em12's full video feature set (4K 160 Mbps, shutter speed/angle,
ISO/EI, OM-Cinema 1/2, night vision, custom AF sets, focus scale, 9 h limit,
red tally, etc.) with the strings that rendered as `a`s replaced by English
labels.

**Caveat from testing:** on the owner's camera, C-AF appeared broken after
flashing this build (no green AF boxes, flashing highlight warning on
half-press; a re-flash did not fix it). The owner reverted to the v2+tally build.
The cause was not isolated. Treat this image as experimental / reference only.
The source of em12 v1.6.0 is not published, so the selected features could not
be cleanly ported onto v2.

Details: `builds/em12-v1.6.0-english-20261222/README.md`.

### 3. v2 + V11 electronic shutter sounds — experimental partial

Adds a C1 row **E-Shutter Sound** with `Off, Std, Low, Triple, PENTAX ME, A92,
Z8, Kodak, Ciallo, Nyan`, ported from em12-firmware v1.4.9. Emulator-tested;
not camera-tested. This predates the corrected tally, so its red frame does
**not** work; it is kept as a research artifact. It does not include the later
v1.6 sound-volume control or any of V2/V4/V15/V18.

Details: `builds/em1ii-v2-tally-v11-20261222/README.md`.

## Not ported (yet)

Selected em12 v1.6.0 features were **not** ported to the v2 base:
V2 shutter speed/angle, V4 OM-Cinema + Soft Tone, V15 ten custom looks, V18
debug logging. v1.6.0's build source was never published; these features are
compiled MN10300 VM code plus new tables. V2/V4 share a new video super-menu,
V15 needs the Stage13 LOOK engine the v2 base lacks, and V18 is an 8-hook debug
module tied into the shared v1.6 code cave. See `docs/port-notes.md`.

## Layout

- `builds/` — flashable images, READMEs and rebuild scripts.
- `docs/port-notes.md` — what was tried and what the binary findings were.
- `docs/hack-picklist-20261222.md`, `docs/hack-picker-20261222.html` — feature
  picker used while planning the next build.

## Provenance / rebuild notes

- Official 3.7.0: SHA-256 `691a8a8e90af75b3848b70856a3a49ef24d72394cdfd2766fa37bdfe6325de70`
- `em1ii-final-mod` v2: SHA-256 `4aff82ee22f74b87cbf77747b11982c94e5fcf25fe64028574547587120d17ed`
- The build scripts assume the original working-tree layout (`stock/`,
  `em12-firmware/`, `em1ii-final-mod/` next to the deliverables tree). They
  import the public em12-firmware container helpers and use the upstream
  patches. This repo keeps them as-is; adjust paths if you rebuild elsewhere.
- Do not redistribute Olympus firmware commercially. This is personal research,
  not affiliated with OM Digital Solutions. Third-party code and look/material
  provenance is noted in the individual READMEs.
