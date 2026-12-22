# E-M1 II — v2+tally base + V11 electronic shutter sounds

**Status: PARTIAL build — only V11 of your five picks has been added.**
V2, V4, V15 and V18 are **not** in this image yet. Do not expect the full
requested feature set from this BIN.

- Base: `em1II-final-mod v2 + tally` — `45b6cfddc800cdce9771903421a9479f826fe4f0e20c8d837f99841d10e3719c`
- Result: `E1259999.BIN` — `5e48f058de48a2e50dd50b9d9e94b753ac2fd671950207219101a74c2aeef5a3`
- The base contains the earlier tally code, but **the red frame does not work in this build**: that port missed the `detail()` hook. Use `em1ii-v2-tally-fixed-20261222` for a working tally.

## What was added — V11 e-shutter sounds

Ported from em12-firmware **v1.4.9** (`E125_v1.4.9_ES_SHUTTER_9SOUNDS.BIN`), the
predecessor of the v1.6.0 sounds. Its whole 3,440-hunk main-block patch applies
byte-for-byte to the v2+tally base; 3 of its resource hunks also matched v2.

**C1 now has a 6th row, `E-Shutter Sound`**, with 10 values:

`Off`, `Std`, `Low`, `Triple`, `PENTAX ME`, `A92`, `Z8`, `Kodak`, `Ciallo`, `Nyan`

- `Off` — silent
- `Std` — original electronic shutter sound
- `Low` — single soft click
- `Triple` — three-click burst
- `PENTAX ME`, `A92`, `Z8`, `Kodak`, `Ciallo`, `Nyan` — alternate sounds
- Save setting: the original v1.4.9 notes say setting **1025**; stored across
  power cycles on the real camera.
- Triggered by electronic-shutter exposure only: single, continuous and
  L/H silent burst each frame; mechanical shutter does not play it.
- **Not included:** the separate low/mid/high e-shutter volume control that
  comes with the v1.6.0 version. v1.4.9 predates it.

## English labels

The v1.4.9 patch only writes Chinese labels (it reuses stock `Color Filter`
slots), so the English UI would have shown stock leftovers. This build replaces
those English strings in place:

- dialog title `Color Filter` → `E-Shutter`
- option names `N:None`, `R:Red`, `G:Green`, `N:Normal`, `For green image effect.`,
  `S:Sepia`, `B:Blue`, `Or:Orange`, `Change Color Image`, `Ye:Yellow` → the sound
  names listed above
- help lines from the old Color Filter descriptions → new one-line descriptions
- the C1 row label (all 12 exact `Test picture without \r\nsaving.` slots) → `E-Shutter Sound`

No Chinese resource strings were added to v2. The Chinese-language UI is
unchanged by those English relabels.

## Verification

- `om-emu --model E125 --lang en` boots the result: passed, no CPU faults.
- C1 page reads `E-Shutter Sound  Off`; opening it shows `E-Shutter` with the
  10 choices and correct English descriptions. Choosing `Std` closes the popup
  and the C1 row reads `E-Shutter Sound  Std` (`preview-e-shutter-menu.png`,
  `preview-c1-row.png`).
- Not yet tested on the camera. The emulator has no working E125 NVRAM, so
  setting persistence across a reboot could not be tested here; that was
  verified by the upstream v1.4.9 author on hardware.

## Files

| file | purpose |
|---|---|
| `E1259999.BIN` | flashable image (also the name to use in `DCOLYMP/`) |
| `build_v11.py` | rebuilds it from the v2+tally base + the JSON patch |
| `E125_v1.4.9_ES_SHUTTER_9SOUNDS.patch.json` | em12 v1.4.9 patch manifest |
| `preview-c1-row.png` | C1 page showing the new row |
| `preview-e-shutter-menu.png` | the 10-option popup |

Rebuild:
```bash
cd deliverables/em1ii-v2-tally-v11-20261222
python3 build_v11.py
```

## Still missing from your request

- V2 — video shutter speed / angle
- V4 — OM-Cinema 1/2 + Soft Tone video picture modes
- V15 — ten custom colour looks
- V18 — debug logging

Those four are only in em12 v1.6.0, whose build source has not been published;
they are not a simple string/data patch. This build is the one finished piece so
far.

## V18 attempt (not included)

A first test copied v1.6.0's debug module (`0x4b8420..0x4b9183`, zero-filled in
v2) and its three entry hooks (`0x33131a`, `0x331360`, `0x607778`). It crashed
in om-emu during card init (`S-CARD dcf number`) at runtime pc `0x604dd870`
(block offset `0x4bc850`, a data table in v1.6, not code). That module is not
self-contained: it calls back into v1.6's shared new code/data. No V18 code is
in the delivered BIN.

### V18 follow-up (round 2, still not included)

Further tracing showed the debug module has **eight** branch hooks into it, not
three (`0x2ba704`, `0x33131a`, `0x331360`, `0x3e66e5`, `0x3e6742`, `0x3e67c7`,
`0x3ea0b8`, `0x607730`, `0x607778`; some were 5-byte jmps, one a call). With all
eight applied and v1.6's new code/data cave `0x4b1390..0x4ca900` merged in, the
image boots in om-emu **without a card**, but with any card it stops in S-CARD
init (`FILECLBK still busy`), like em12 v1.6.0 itself does in this emulator.
That clone also imports the shared new menu data and is not a clean V18-only
port, so it is not shipped. The delivered BIN is still the V11-only build.
