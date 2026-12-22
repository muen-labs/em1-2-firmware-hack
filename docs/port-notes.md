# E-M1 II — em12 v1.6.0 port notes

These are working notes from the attempt to move selected em12 v1.6.0 features
onto the em1II-final-mod v2 (+ red-frame tally) base.

## Upstream source

The v1.6.0 release (2026-12-22) publishes only `E125_v1.6.0_D13.BIN`. Tag
`v1.6.0` / branch `feature/1.6.0-stable` add only a D13 README; the
`scripts/` tree contains older, v1.5.2-era tools. There are no v1.6 builders,
no patch manifest, no Actions artefacts, and no forks. `main` has only some old
v1.4.5 shutter-sound "plan B" scripts (irrelevant to v1.6).

## What the diff showed

Decoded block 0, v1.5.2 → v1.6.0 D13: 35,553 bytes changed, 5,776 contiguous
runs. About 99.5% of the old bytes are identical in v2+tally, but a blind
"apply every old==v2 diff" drags in the whole v1.6 feature set and still fails
on 165 bytes from earlier v1.5.2 hooks/caves/pointer tables.

### V18 — debug logging

- New module in zero space `0x4b8420..0x4b9183` (~3.4 KB) with
  `C:\DEBUG\D0000000.LOG`, `C:\DEBUG`, `C:\DEBUG\D02STATE.IDX`.
- **Eight** branch hooks into the module (not three):
  `0x2ba704`, `0x33131a`, `0x331360`, `0x3e66e5`, `0x3e6742`, `0x3e67c7`,
  `0x3ea0b8`, `0x607730`, `0x607778`.
- Copying module + hooks alone crashed during card init at offset `0x4bc850`
  (a v1.6 data table, not code). Filling v1.6's new code/data cave
  `0x4b1390..0x4ca900` made it boot only with `--no-card`; any card stops at
  S-CARD / FILECLBK busy — the same thing em12 v1.6.0 itself does in om-emu.
  That clone also brings in the shared new video-menu data. Not shipped.

### V2 + V4 — video shutter angle / OM-Cinema

- New shared "video super menu" VM block around `0x4c6a28..0x4c72xx`, keyed by
  message ids (0x5a04 for the OM-Cinema/picture mode path, 0x5a0b for shutter
  speed/angle). New strings at resource `0x84c418` and `0x77a39c`/`0x77a3c0`.
- They also need a new setting/persistence path and video-format math; not a
  data-only patch and not separable from the shared block.

### V15 — ten custom looks

- v1.6 adds four 0x3C-byte colour records (Velvia, Kodachrome64, Soft
  Portrait, Cool Chrome), a ten-name ASCII table at `0x4bd984`, and ~4–5 KB of
  new handler/UI code.
- The v2 base has **no Stage13 LOOK engine** at all (no original 0x240-byte
  Stage13 blob, no rewritten descriptor tables, count is 6 not 7). Porting
  would first mean re-adding the whole earlier LOOK engine.

## V11 — electronic shutter sounds (the one piece that did port)

em12 v1.4.9 (`E125_v1.4.9_ES_SHUTTER_9SOUNDS.BIN`) has a published 3,531-hunk
patch. All 3,440 main-block hunks match the v2+tally bytes exactly; 3 of 91
resource hunks matched. The result added the C1 `E-Shutter Sound` row (10 values,
9 sounds) and English labels. Tested in om-emu. Not camera-tested.
See `builds/em1ii-v2-tally-v11-20261222/`.

## Red-frame tally: the missed detail() hook

The working tally is two pieces from em12 v1.5.1:

1. `frame()` — hooked in the display-list builder at `0xd587c8`; draws the four
   2-pixel rectangles.
2. `detail()` — at `0x12c5eac`, hooked from `0xe73be2`; stores the current
   display-geometry pointer into the `STATE` dword that `frame()` compares to
   `0x01e002d0` / `0x03000400`.

The first v2 tally port only moved `frame()` into a free cave and zeroed its
own `STATE`. Nothing ever filled that state, so the red branch was never taken.
After adding `detail()` (and setting its STATE address to the ported cave state),
om-emu `--no-card` shows `STATE = 0x01e002d0` like v1.5.1, and the owner
confirmed the red frame on camera. The corrected build is
`builds/em1ii-v2-tally-fixed-20261222/`.
