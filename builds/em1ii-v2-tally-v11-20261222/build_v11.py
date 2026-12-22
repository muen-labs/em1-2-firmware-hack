#!/usr/bin/env python3
"""Build E-M1 II v2+tally + em12 v1.4.9 electronic-shutter sounds (English labels).

Base  : deliverables/em1ii-v2-tally-20261222/E1259999.BIN  (SHA 45b6cfdd...)
Patch : E125_v1.4.9_ES_SHUTTER_9SOUNDS.patch.json (em12-firmware tag v1.4.9)
Result: E1259999.BIN in this folder (SHA 5e48f058...)

The v1.4.9 patch is relative to em12 v1.4.8. All 3440 of its main-block
(block 0) hunks match the v2+tally image exactly and are applied. Its resource
(block 1) hunks were for v1.4.8's already-modified language pools and do NOT
match v2, so instead this script changes the English strings the new feature
reuses (dialog title, 10 option names, 10 help lines, C1 row label).
"""
import hashlib
import json
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
BASE = HERE.parent / "em1ii-v2-tally-20261222" / "E1259999.BIN"
PATCH = HERE / "E125_v1.4.9_ES_SHUTTER_9SOUNDS.patch.json"
OUT = HERE / "E1259999.BIN"

EXPECT_BASE = "45b6cfddc800cdce9771903421a9479f826fe4f0e20c8d837f99841d10e3719c"
EXPECT_OUT = "5e48f058de48a2e50dd50b9d9e94b753ac2fd671950207219101a74c2aeef5a3"


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def unpack_main(raw: bytes) -> bytearray:
    """Find block 0 by walking the OE header chain (same block list as build.py)."""
    import importlib.util

    build_py = ROOT / "em12-firmware" / "scripts" / "pm8" / "build.py"
    spec = importlib.util.spec_from_file_location("_em12_pm8_build", build_py)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    main, _ = mod.unpack(raw)
    return bytearray(main), mod


def decode_resource(raw: bytes, mod) -> bytearray:
    return bytearray(mod.transpose(raw[0x1600000 + 32:0x1600000 + 32 + 26214336]))


def main() -> int:
    raw = bytearray(BASE.read_bytes())
    if sha(raw) != EXPECT_BASE:
        raise SystemExit("base SHA mismatch: " + sha(raw))
    pj = json.loads(PATCH.read_text(encoding="utf-8"))
    main_b, mod = unpack_main(bytes(raw))
    res = decode_resource(raw, mod)

    # --- 1. all v1.4.9 block-0 hunks (all match v2+tally, asserted) -----------
    n = 0
    for p in pj["patches"]:
        if p["block"] != 0:
            continue
        off = int(p["decoded_body_offset"], 16)
        before = bytes.fromhex(p["before"])
        after = bytes.fromhex(p["after"])
        if main_b[off:off + len(before)] != before:
            raise SystemExit(f"block0 before mismatch @ {off:#x}")
        main_b[off:off + len(after)] = after
        n += 1
    print(f"block0 v1.4.9 hunks applied: {n}")
    # Only three block-1 hunks (resource strings) happened to match v2 stock;
    # the other 88 were relative to em12 v1.4.8's already-modified pools.
    n1 = 0
    for p in pj["patches"]:
        if p["block"] != 1:
            continue
        off = int(p["decoded_body_offset"], 16)
        before = bytes.fromhex(p["before"])
        after = bytes.fromhex(p["after"])
        if res[off:off + len(before)] == before:
            res[off:off + len(after)] = after
            n1 += 1
    print(f"block1 v1.4.9 hunks applied where they matched: {n1}")

    # --- 2. English labels for the reused stock slots --------------------------
    # (offset is in the decoded resource block; old->new, UTF-16LE in place)
    LABELS = [
        # spinner option names (index 0..9 in display order)
        (0xaf452e, "N:None", "Off"),
        (0xad34e4, "R:Red", "Std"),
        (0xad349a, "G:Green", "Low"),
        (0xaf453c, "N:Normal", "Triple"),
        (0xad8ac4, "For green image \r\neffect.", "PENTAX ME"),
        (0xad34f0, "S:Sepia", "A92"),
        (0xad348c, "B:Blue", "Z8"),
        (0xad34be, "Or:Orange", "Kodak"),
        (0xad8b28, "Change Color Image", "Ciallo"),
        (0xad3500, "Ye:Yellow", "Nyan"),
        # dialog title
        (0xad83b8, "Color Filter", "E-Shutter"),
        # help lines (display order)
        (0xad87f0, "For monochrome \r\nimage.", "E-shutter sound off."),
        (0xad8898, "Useful in shooting \r\ntelephoto shots \r\nat distances.", "E-shutter: original sound."),
        (0xad8a60, "For blue image effect.", "Single soft click."),
        (0xad8af8, "Change Color Saturation", "Triple shutter click."),
        (0xad8820, "Useful for clear \r\ncontrast between \r\nblue sky with clouds.", "Shutter sound: Pentax ME."),
        (0xad8a8e, "For purple image \r\neffect.", "Shutter sound: A92."),
        (0xad8a2c, "For sepia image \r\neffect.", "Shutter sound: Z8."),
        (0xadc9d2, "PC/Custom Print@A01F@", "Kodak Brownie sound."),
        (0xad8902, "Dramatically providing \r\nthe darkest sky tones \r\nand brightest clouds.", "E-shutter: Ciallo."),
        (0xad8990, "Improving skin tones, \r\nand bringing out \r\nfacial expressions \r\nof portraits.", "E-shutter: Nyan."),
    ]
    for off, old, new in LABELS:
        ob = old.encode("utf-16le")
        nb = new.encode("utf-16le")
        if res[off:off + len(ob)] != ob:
            raise SystemExit(f"resource label mismatch @ {off:#x}: {old!r}")
        if len(nb) > len(ob):
            raise SystemExit(f"label too long: {new!r} > {old!r}")
        res[off:off + len(ob)] = nb + b"\0" * (len(ob) - len(nb))

    # C1 row label: the old stock string is present in several language slots;
    # replace all exact occurrences so whichever English slot is active is covered.
    old = "Test picture without \r\nsaving.".encode("utf-16le")
    new = "E-Shutter Sound".encode("utf-16le")
    i = 0
    found = 0
    while True:
        i = res.find(old, i)
        if i < 0:
            break
        if i + len(new) > i + len(old):
            raise SystemExit("row label too long")
        res[i:i + len(old)] = new + b"\0" * (len(old) - len(new))
        found += 1
        i += len(old)
    print(f"C1 row label occurrences replaced: {found}")
    if found == 0:
        raise SystemExit("C1 row label not found")

    mod.putblock(raw, 0, bytes(main_b))
    mod.putblock(raw, 0x1600000, bytes(res))
    if sha(raw) != EXPECT_OUT:
        raise SystemExit("output SHA mismatch: " + sha(raw) + " expected " + EXPECT_OUT)
    OUT.write_bytes(raw)
    print("built", OUT, "sha256", sha(raw))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
