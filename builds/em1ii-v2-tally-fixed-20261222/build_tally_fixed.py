#!/usr/bin/env python3
"""Build em1II-final-mod v2 + "tally": a thin red frame while movie recording.

Inputs (all in this workspace):
  stock/OLY_E_125_3700_0000_0000.BIN       official E-M1 Mark II firmware 3.7.0
  em1ii-final-mod/                         Rezurmas/em1ii-final-mod v2 (checked out at f1c5d98)
  em12-firmware/scripts/pm8/build.py       OE container unpack/repack (jinl1874/em12-firmware)

The tally logic is the "录像细红框" from jinl1874/em12-firmware v1.5.1-alpha
(scripts/pm8/build8.py, frame()).  It is relocated here into free 0xFF padding of
the v2 build (runtime 0x60044300, decoded block-0 offset 0x232e0), with state at
0x600444c0.  It hooks the display-list builder at decoded offset 0xd587c8 and
draws a 2-pixel red border only while the movie recording state is active.

Usage:
  python build_tally.py [--stock PATH] [--out PATH]

Result (fixed): SHA-256 45b6cfddc800cdce9771903421a9479f826fe4f0e20c8d837f99841d10e3719c
"""
import argparse
import hashlib
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
WS = HERE.parents[1]
STOCK = WS / "stock" / "OLY_E_125_3700_0000_0000.BIN"
EM1 = WS / "em1ii-final-mod"
EM12_PM8 = WS / "em12-firmware" / "scripts" / "pm8"

STOCK_SHA = "691a8a8e90af75b3848b70856a3a49ef24d72394cdfd2766fa37bdfe6325de70"
V2_SHA = "4aff82ee22f74b87cbf77747b11982c94e5fcf25fe64028574547587120d17ed"
FINAL_SHA = "912b708f68381f189a7431a523a18d6645f24553ba13898cf5cb1764ceab21c8"
V2_PATCH = EM1 / "patches" / "em1II-final-mod-v2.patch.json"

# Decoded block-0 offsets (runtime address - 0x60021020).
CAVE = 0x232e0          # runtime 0x60044300, 0xFF padding in v2 build
STATE = CAVE + 0x1c0    # runtime 0x600444c0, 8 zero bytes
HOOK = 0xd587c8         # stock display-list builder: 00 42 1c 04 42 0c
HOOK_OLD = bytes.fromhex("00421c04420c")
ICON_HOOK = 0xe73be2
ICON_CODE = 0x12c5eac
ICON_HOOK_OLD = bytes.fromhex("f1ec70a015")


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def die(msg):
    raise SystemExit("ERROR: " + msg)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--stock", default=str(STOCK))
    ap.add_argument("--out", default=str(HERE / "E1259999.BIN"))
    args = ap.parse_args()
    stock = Path(args.stock)
    out = Path(args.out)

    if not stock.is_file():
        die(f"stock firmware not found: {stock}")
    if sha256(stock.read_bytes()) != STOCK_SHA:
        die("stock is not the official E-M1 Mark II 3.7.0 file (SHA-256 mismatch)")

    sys.path.insert(0, str(EM12_PM8))
    import build as b12          # noqa: E402  (em12-firmware container helpers)
    import build8 as b8          # noqa: E402  (its frame() generator)

    with tempfile.TemporaryDirectory(prefix="em1ii-tally-") as td:
        v2 = Path(td) / "em1II-final-mod-v2.bin"
        r = subprocess.run([sys.executable, str(EM1 / "apply_patch.py"), str(stock), str(V2_PATCH), str(v2)])
        if r.returncode != 0:
            die("the em1II-final-mod v2 patcher failed")
        raw = v2.read_bytes()
        if sha256(raw) != V2_SHA:
            die("v2 output hash mismatch")

        data, blocks = b12.unpack(raw)
        if data[CAVE:CAVE + 0x200] != b"\xff" * 0x200:
            die("CAVE is no longer free in this v2 build")
        if data[STATE:STATE + 8] != b"\xff" * 8:
            die("STATE is no longer free in this v2 build")
        if data[HOOK:HOOK + 6] != HOOK_OLD:
            die("display hook bytes differ from stock")

        # Point the em12 frame generator at this build's cave/state, then apply:
        #   hook 6 bytes -> jmp CAVE + nop
        #   CAVE..CAVE+289 <- frame()
        #   STATE..STATE+8 <- 0
        b8.CAVE = CAVE
        b8.STATE = STATE
        b8.HOOK = HOOK
        code = b8.frame()
        if len(code) != 289:
            die(f"unexpected frame() length {len(code)}")

        d = bytearray(data)
        d[CAVE:CAVE + len(code)] = code
        d[STATE:STATE + 8] = bytes(8)
        d[HOOK:HOOK + 6] = b12.jump(HOOK, CAVE) + b"\xcb"

        # The frame() block alone cannot paint: its STATE guard is filled by the
        # "detail" code that v1.5.1 hooks at the info-icon site.  That detail
        # stores the current display-geometry pointer (0x01e002d0 / 0x03000400)
        # into STATE every time it runs.  Without this the state stayed zero and
        # recording never took the red branch.
        if data[ICON_CODE:ICON_CODE + 84] != b"\xff" * 84:
            die("ICON_CODE area is not free in this v2 build")
        if data[ICON_HOOK:ICON_HOOK + 5] != ICON_HOOK_OLD:
            die("icon hint-hook bytes differ from stock")
        detail = b8.detail()
        if len(detail) > 84:
            die(f"unexpected detail() length {len(detail)}")
        d[ICON_CODE:ICON_CODE + 84] = detail + b"\xff" * (84 - len(detail))
        d[ICON_HOOK:ICON_HOOK + 5] = b12.jump(ICON_HOOK, ICON_CODE)

        fw = bytearray(raw)
        b12.putblock(fw, 0, d)
        got = sha256(fw)
        if got != FINAL_SHA:
            die(f"unexpected result SHA-256 {got} (wanted {FINAL_SHA})")

        # Structural checks: block 0 decodes/checks, the other 4 blocks are untouched.
        d2, blocks2 = b12.unpack(bytes(fw))
        if d2 != d or blocks2[1:] != blocks[1:]:
            die("repack round-trip check failed")
        if fw[64 + len(d):] != raw[64 + len(d):]:
            die("bytes outside block 0 changed")

        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(fw)
        if sha256(out.read_bytes()) != FINAL_SHA:
            die("written file does not read back correctly")
        print(f"OK: {out} = em1II-final-mod v2 + tally (with detail hook)")
        print(f"SHA-256 {FINAL_SHA}")
        print(f"block-0 main SHA {sha256(d)}")


if __name__ == "__main__":
    main()
