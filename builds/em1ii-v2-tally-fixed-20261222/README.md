# E-M1 II v2 + red recording frame — corrected tally build

**Camera-confirmed 2026-12-22:** after flashing this build the owner reported `its good` — the red recording frame works.

Base: **em1II-final-mod v2** (SHA `4aff82ee…`)  
Result: **E1259999.BIN**, SHA-256
`912b708f68381f189a7431a523a18d6645f24553ba13898cf5cb1764ceab21c8`

This supersedes the earlier tally build `45b6cfdd…` (the one that showed no
red border). Do **not** use that older tally image for the frame.

## Why the previous tally did not show

The v1.5.1 red-frame implementation consists of **two** pieces:

1. `frame()` in the display-list builder — draws the border.
2. `detail()` at the info-icon site (`0x12c5eac`, hook at `0xe73be2`) — stores
   the current display-geometry pointer into the `STATE` dword that `frame()`
   compares against.

The earlier `build_tally.py` ported only `frame()`. It zeroed `STATE`, so the
comparison never matched and the red branch was never taken. The missing
`detail()` piece is now included (the 62-byte function at `0x12c5eac` and its
5-byte jump at `0xe73be2`, same addresses as the original v1.5.1 build).

Evidence: in om-emu with `--no-card`, v1.5.1 has `STATE = 0x01e002d0` after
boot; the corrected build now has the same value. The older 45b6 build had
`STATE = 0`. (With a card, both v1.5.1 and this build show STATE 0 at this early
idle point; the detail path is reached later.)

## Verification

om-emu cannot complete an E125 movie recording (S-CPU2 stop), so the border
was never seen in emulation; this build was boot-tested there only (`--no-card`
and default card: passed, no CPU faults). On the real camera the owner confirmed
the red frame works (2026-12-22).

No menu toggle exists; the frame is automatic only while recording. Everything
else is unchanged from v2: ISO-Auto, 1000-select, Fn2 range, sleep/APO, 9 h
movie limit, arrow/key functions, `_` filenames, etc.

## Files

| file | purpose |
|---|---|
| `E1259999.BIN` | flash this (put in `DCOLYMP/E1259999.BIN`) |
| `build_tally_fixed.py` | rebuild from stock via v2 + the two tally parts |
| `SHA256SUMS.txt` | hashes |
| `../em1ii-v2-tally-20261222/` | the older, faulty tally build (kept for reference) |
