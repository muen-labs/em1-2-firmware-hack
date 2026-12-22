# E-M1 Mark II hack pick-list — 2026-12-22

**Checkbox version:** open [hack-picker-20261222.html](hack-picker-20261222.html) in a browser.

Base after the revert: **em1II-final-mod v2 + tally** (`E1259999.BIN`, SHA-256
`45b6cfdd…e3719c`). Pick IDs below (e.g. `V1, V4, V8, S2`) and I'll build/port
what is feasible onto that base.

**Effort key:** EASY = small patch, source exists; MED = several hooks/menus,
source mostly exists; HARD = only in em12 v1.6.0, whose build source was never
published, so it needs binary reverse-engineering first. All ports need a new
emulator test and then a camera test.

## Video-related (from em12-firmware)

| ID | Hack | What it does / notes | Effort |
|---|---|---|---|
| V1 | 4K UHD 160 Mbps | 3840×2160 24/25/30p gets 100 or 160 Mbps option (resets to 100 each boot); C4K 24p already 237 Mbps | HARD |
| V2 | Video shutter speed / angle | switch speed↔angle, angle display in P/A, adjust in S/M | HARD |
| V3 | ISO/EI switch + EI display | EI readout; EI 200 standard / 400 OM-Log; extends auto ISO to L64/L100/25600 | HARD |
| V4 | OM-Cinema 1 / 2 + Soft Tone picture modes | added beside Flat / OM-Log400 in video Picture Mode | HARD |
| V5 | Night-vision display | dark-red monitor mode (Custom D2) | HARD |
| V6 | Custom AF areas | five presets up to 11×11, editable in AF area screen | HARD, most regression-prone |
| V7 | Focus scale overlay | focus scale moved above viewfinder; MF + hybrid-focus ring support | HARD |
| V8 | AF-ON button assignment | assign AF-ON to a button; S-AF one-shot, C-AF press-and-hold | MED |
| V9 | Half-press keeps side info | keeps ISO/IS/drive/quality/picture-style icons while half-pressed (basic info + Custom 2) | EASY |
| V10 | Digital crop 1.2–2× | center crop steps, shortcut on a button; still JPEG path; 2× + electronic-shutter focus bug history | MED |
| V11 | Electronic shutter sounds | 9 sounds, separate volume levels; e-shutter only | MED |
| V12 | Fish-eye compensation unlock | menu unlock, experimental; little/no visible correction on AF lenses | MED |
| V13 | XPAN 65:24 + extra aspect ratios | 65:24 5184×1920 JPEG, 2:1/17:9/2.39:1/5:4; display-layer changes | MED–HARD |
| V14 | 12-zone Colour Wheel / HSL | Color Creator wheel, 12 hue/sat/light zones, grayscale | MED–HARD |
| V15 | Ten custom colour looks | six Stage13 looks + Velvia / Kodachrome64 / Soft Portrait / Cool Chrome | HARD |
| V16 | JPEG noise-reduction / sharpness reduction | D1 switch lowering JPEG NR+sharpening by one step | HARD (v1.6 only) |
| V17 | Q-LUT / custom LUT slots | card-loaded looks / H1 Custom LUT entry family; older em12 line | MED–HARD |
| V18 | Debug logging | writes DEBUG logs to card; mainly diagnostic | HARD |

## Already in the restored v2+tally build (no need to pick)

- ISO-Auto upper limit 12800 / 25600 and default 64–160
- select up to 1000 pictures; Fn2 from–to range select
- Sleep 15/30 s, Auto Power Off 1 min
- 9 h movie recording limit
- `_` in filenames; full button functions on arrow keys; trash = B-Fn1
- red recording-frame tally (our port of the em12 v1.5.1 red frame)

## Separate road (not em12 ports)

| ID | Idea | Status |
|---|---|---|
| X1 | Replace the built-in looks with M-Film looks (Portra/Ektar/Velvia/HP5/Tri-X…) | possible only approximately: fit each `.cube` to the 24×int16 Stage13 record (12 hue/light bins); no grain/halation; B&W may fit poorly; not done |
| X2 | English labels for an em12 v1.6.0 base | already built as `E125_v1.6.0_D13_English.BIN`; the AF/overlay issue is still unresolved |
| X3 | Reset settings / rollback check | after reverting, if C-AF is still odd, Reset Settings (Setup → Reset/Myset) |

## Not available on this camera

10-bit video, 4K 50/60p, FHD 120p, Live ND, handheld high-res, star AF,
subject recognition. No E-M1 II firmware mod adds these.

## Known em12 v1.6.0 warnings (for whichever ports come from it)

- v1.6.0 D13 is brand-new / initially camera-tested; early builds had black
  screen, restart, key lock-up and C4K 24p stop-freeze reports.
- The AF-area and focus-scale paths were explicitly listed as still needing
  retesting. Use stock AF targets when testing.
- A 2× digital crop + electronic-single-shutter + S-AF/S-AF+MF path had a
  half-press no-response bug in v1.5.2, said fixed in D12/D13.
