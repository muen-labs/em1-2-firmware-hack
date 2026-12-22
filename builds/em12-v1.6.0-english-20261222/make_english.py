#!/usr/bin/env python3
"""Replace the Chinese UI labels that em12-firmware v1.6.0 D13 left in its menus with English.

The v1.6.0 BIN is the source.  Every replacement is in place, same UTF-16LE string slot
(shorter English text is NUL-terminated and zero-padded); block 0 and block 1 are
re-checksummed/re-scrambled with the em12-firmware OE helpers.

Usage: python3 make_english.py SOURCE_D13.BIN OUTPUT.BIN

Source SHA-256 (v1.6.0 D13, unchanged): d5ca2cb0edf053d66963d7cbeb72fb56ea7124401d0d601505dc015455cb66fc
"""
import sys, hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
WS = HERE.parents[1]
sys.path.insert(0, str(WS / "em12-firmware" / "scripts" / "pm8"))
import build as b  # noqa: E402

SRC_SHA = "d5ca2cb0edf053d66963d7cbeb72fb56ea7124401d0d601505dc015455cb66fc"
EXPECT_SHA = "d2c82f0b165ec75d0f9c2c2a97e6a4418443d4320c075f640b96180bbe038c78"

# original Chinese -> English (all are UTF-16 strings seen in the English mode of the D13 UI)
M = {
    # D1: JPEG processing row and help (issue #1)
    "调节JPEG图像降噪和锐化": "JPEG NR/sharp",
    "降低JPEG图像的降噪和锐化强度。": "Reduces JPEG NR.",
    # C1: electronic shutter sound rows (issue #1)
    "电子快门声": "Beep",
    "关闭电子快门声。": "Beep off",
    "原声。": "Std",
    "原声": "Std",
    "轻响": "Low",
    "连响": "Seq",
    "允许": "On",
    "快门声": "Clk",
    "单声清响": "Beep",
    "三连响": "Tri",
    "快门声音": "Beep",
    "电子快门音量": "ES Vol",
    "电子快门": "E-Sh",
    "电子快门@A067@": "E-Sh@A067@",
    "快门减震@A06D@/电子快门@A067@": "AS@A06D@/E-Sh@A067@",
    "电子快门@A067@模式设置": "E-Sh@A067@mode",
    "@A066@电子快门@A067@": "@A066@E-Sh@A067@",
    "@A068@电子快门@A067@": "@A068@E-Sh@A067@",
    "@A069@电子快门@A067@": "@A069@E-Sh@A067@",
    "@A06A@电子快门@A067@": "@A06A@E-Sh@A067@",
    "@A06B@电子快门@A067@": "@A06B@E-Sh@A067@",
    "@A06C@电子快门@A067@": "@A06C@E-Sh@A067@",
    "@A0B1@电子快门@A074@": "@A0B1@E-Sh@A074@",
    "调整电子快门拍摄\r\n或快门减震拍摄的设置。": "E-Shutter settings.",
    "在电子快门拍摄时降噪不工作。": "No NR in E-Sh.",
    "启用电子快门拍摄。\r\n选择快门延迟\r\n释放时间。": "E-Shutter: choose delay.",
    "启用电子快门拍摄。\r\n闪光灯或 @A004@ 将不工作。\r\n请选择快门释放延迟时间。": "E-Shutter: flash/@A004@ off. Set delay.",
    "即使在电子快门拍摄时\r\n降噪也会工作。\r\n在降噪准备过程中\r\n将会听到快门音。": "NR on in E-Sh. Sound during NR prep.",
    "\n最终图像的亮度会有所不同。": "\nMay differ.",
    # C1: Quick LUT help lines (same help strings are reused by the Q-LUT rows)
    "短按开关长按切换": "Tap/Long",
    # A2: custom AF sets
    "自定义对焦选项1": "AF Set 1", "自定义对焦选项2": "AF Set 2", "自定义对焦选项3": "AF Set 3",
    "自定义对焦选项4": "AF Set 4", "自定义对焦选项5": "AF Set 5",
    "自定义对焦1": "AF 1", "自定义对焦2": "AF 2", "自定义对焦3": "AF 3",
    "自定义对焦4": "AF 4", "自定义对焦5": "AF 5",
    "按下按钮触发相机对焦活动": "Press: AF",
    # Video menu
    "4K 码率": "4K BR",
    "适用于4K 24p、25p、30p。\r\n开机时为100 Mbps。": "4K 24-30p only. 100 Mbps default.",
    "ISO/EI切换": "ISO/EI",
    "快门速度/角度切换": "Speed/Ang",
    "选择视频快门的显示方式。\r\n角度根据帧率换算。": "Shutter speed or angle.",
    "快门角度": "Ang.",
    "快门速度": "Spd",
    "视频P/A/S自动曝光。\r\n标准200，OM-Log400为400。": "P/A/S auto. Base 200; Log 400.",
    "淡雅影调": "Soft", "@A077@淡雅影调": "@A077@Soft",
    "@A0C0@淡雅影调": "@A0C0@Soft", "@A0CF@淡雅影调": "@A0CF@Soft",
    # full help/description strings (punctuation-aware)
    "电子快门声：原声。": "Beep: Std",
    "快门声：单声清响": "Beep:1",
    "快门声：三连响": "Beep:3x",
    "快门声：Pentax ME": "Beep: Pentax",
    "快门声：A92": "A92",
    "快门声：Z8": "Z8",
    "快门声：Kodak Brownie": "Beep: Kodak",
    "快门声音：Ciallo": "Beep:Ciallo",
    "电子快门声：Nyan。": "E-Sh: Nyan",
    "变形镜头反@A12D@压@A12E@看": "Anamorphic view",
    "只调整取景显示，不影响录像。\r\n选择开，按右键选择倍率。": "Display only. Right: ratio.",
    "将屏幕调整为暗红色，\r\n减低@A12A@间拍摄屏幕对眼睛的@A12B@激": "Dark red screen; reduces eye glare.",
    "@A12A@视模式": "Night vis",
    # D2 / video monitor: night vision and anamorphic display labels
    "将屏幕调整为暗红色": "Red tint",
    "\r\n减低@A12A@间拍摄屏幕对眼睛的@A12B@激": "\r\nReduces screen glare.",
    # Debug menu
    "Debug日@A12C@程序": "Debug@A12C@log",
    "将运行日@A12C@写入存储卡。": "Write @A12C@ log",
    # Remaining new (v1.4/1.5 family) Chinese labels visible in the English menu
    "数码裁切功能": "D-Crop",
    "按倍率裁切中心画面": "Crop view",
    "色轮配置": "Hue",
    "@A05D@色轮配置": "@A05D@Hue",
}

# Q-LUT help lines are prefixed by the button-function token in the real UI strings.
for _tok in ("@A023@", "@A066@", "@A06C@", "@A01D@", "@A06E@", "@A06F@", "@A06D@", "@A08C@", "@A068@", "@A087@", "@A028@"):
    M[_tok + "：短按开关长按切换"] = _tok + " Tap/Long"


def utf16_strings(buf):
    """Yield (byte_offset, code_units, text) for NUL-terminated printable UTF-16LE runs."""
    n = len(buf) // 2
    i = 0
    while i < n:
        c = buf[2 * i] | (buf[2 * i + 1] << 8)
        printable = (0x20 <= c < 0x7f) or c in (0x0a, 0x0d) or 0x3000 <= c <= 0x9fff or 0xff00 <= c <= 0xffef
        if c and printable:
            j = i
            while j < n:
                c2 = buf[2 * j] | (buf[2 * j + 1] << 8)
                if not c2 or not ((0x20 <= c2 < 0x7f) or c2 in (0x0a, 0x0d) or 0x3000 <= c2 <= 0x9fff or 0xff00 <= c2 <= 0xffef):
                    break
                j += 1
            yield 2 * i, j - i, buf[2 * i:2 * j].decode('utf-16le')
            i = j
        else:
            i += 1


# Single-character stock option values that em12's new English-menu rows reuse.
# They have tight slots (often just one character); use the longest form that fits.
SHORT = {"关": ("No", "N"), "開": ("On", "Y"), "開": ("On", "Y"), "低": ("Lo", "L"), "中": ("Md", "M"), "高": ("Hi", "H")}
SHORT["關"] = ("No", "N")


def replace_in_block(buf, mapping):
    hits = []
    for off, n, s in list(utf16_strings(buf)):
        if s not in mapping and s not in SHORT:
            continue
        # A few option lists separate entries by two NUL code units.  We may use
        # the first of those for one more character, keeping the second as the
        # terminator.  Never extend into non-NUL data.
        cap = n
        while cap < n + 4 and buf[off + 2 * cap:off + 2 * cap + 2] == b'\0\0':
            cap += 1
        if s in SHORT:
            txt = next((x for x in SHORT[s] if len(x) <= cap - 1), None)
            if txt is None:
                continue
        else:
            txt = mapping[s]
        new = txt.encode('utf-16le')
        assert len(new) <= 2 * cap and len(new) + 2 <= 2 * cap, (s, len(new) // 2, n, cap)
        buf[off:off + 2 * cap] = new + b'\0' * (2 * cap - len(new))
        hits.append((off, s))
    return hits


def main():
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    raw = src.read_bytes()
    if hashlib.sha256(raw).hexdigest() != SRC_SHA:
        raise SystemExit("source is not the v1.6.0 D13 image (SHA-256 mismatch)")
    fw = bytearray(raw)

    main, blocks = b.unpack(raw)
    main = bytearray(main)
    hits_main = replace_in_block(main, M)
    assert hits_main, "no main-block labels replaced"
    b.putblock(fw, 0, bytes(main))

    # Block 1 is the resource/language block at raw offset 0x1600000, n = 26214336.
    res_off, res_len = 0x1600000, 26214336
    res = bytearray(b.transpose(raw[res_off + 32:res_off + 32 + res_len]))
    hits_res = replace_in_block(res, M)
    assert hits_res, "no resource-block labels replaced"
    b.putblock(fw, res_off, bytes(res))

    # verify container roundtrip and that only those two blocks changed
    d2, blocks2 = b.unpack(bytes(fw))
    assert d2 == bytes(main), "main block roundtrip failed"
    assert blocks2[0] != blocks[0] and blocks2[1] != blocks[1]
    assert blocks2[2:] == blocks[2:], "a block other than 0/1 changed"
    # resource readback
    res2 = b.transpose(bytes(fw[res_off + 32:res_off + 32 + res_len]))
    assert res2 == bytes(res), "resource roundtrip failed"

    got = hashlib.sha256(fw).hexdigest()
    out.write_bytes(fw)
    print("source ", SRC_SHA)
    print("output ", got)
    print("main hits", len(hits_main), "resource hits", len(hits_res))
    for off, s in hits_main:
        print("  main 0x%x %r -> %r" % (off, s, M.get(s) or SHORT.get(s)))
    for off, s in hits_res:
        print("  res  0x%x %r -> %r" % (off, s, M.get(s) or SHORT.get(s)))
    if EXPECT_SHA != "__TO_FILL__":
        assert got == EXPECT_SHA, ("unexpected output SHA", got)
    else:
        print("EXPECT_SHA placeholder; fill it in after first build")


if __name__ == "__main__":
    main()
