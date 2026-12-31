#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 plugins/bidmaster/icon.png（纯标准库，无第三方依赖）。

MiniMax Code 等市场只接受 png/jpg/webp 图标，仓库里的 ai.workbuddy/assets/icon.svg
不能直接用。本脚本按同一套几何参数把 SVG 光栅化成 256x256 PNG，结果可复现。

用法：
    python tools/make_icon.py            # 写入 plugins/bidmaster/icon.png
    python tools/make_icon.py --check    # 只校验现有文件是否与脚本输出一致
"""

import argparse
import struct
import sys
import zlib
from pathlib import Path

SIZE = 256          # 输出边长（像素）
SS = 3              # 每像素超采样倍数（3x3 = 9 个采样点）
UNIT = 128.0        # SVG viewBox 边长

BLUE = (0x1F, 0x4F, 0xD8)
WHITE = (0xFF, 0xFF, 0xFF)
FOLD_LIGHT = (0xD8, 0xE3, 0xFF)
FOLD_MID = (0xB9, 0xCB, 0xFF)


def in_rounded_rect(x, y, x0, y0, x1, y1, r):
    if x < x0 or x > x1 or y < y0 or y > y1:
        return False
    cx = min(max(x, x0 + r), x1 - r)
    cy = min(max(y, y0 + r), y1 - r)
    return (x - cx) ** 2 + (y - cy) ** 2 <= r * r


def in_polygon(x, y, pts):
    inside = False
    n = len(pts)
    for i in range(n):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % n]
        if (y1 > y) != (y2 > y):
            if x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
                inside = not inside
    return inside


def seg_dist(x, y, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    length2 = dx * dx + dy * dy
    t = 0.0 if length2 == 0 else max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / length2))
    px, py = ax + t * dx, ay + t * dy
    return ((x - px) ** 2 + (y - py) ** 2) ** 0.5


def sample(x, y):
    """返回 (r, g, b, a)，坐标为 SVG 用户单位。"""
    if not in_rounded_rect(x, y, 0, 0, UNIT, UNIT, 28):
        return (0, 0, 0, 0)
    color = BLUE
    # 文档主体：圆角矩形去掉右上折角三角
    if in_rounded_rect(x, y, 34, 26, 92, 106, 6) and not in_polygon(x, y, [(74, 26), (92, 26), (92, 44)]):
        color = WHITE
        # 折角：先浅色三角，再叠深一点的折页
        if in_polygon(x, y, [(74, 26), (74, 44), (92, 44)]):
            color = FOLD_LIGHT
            if in_polygon(x, y, [(74, 26), (92, 44), (80, 44), (74, 38)]):
                color = FOLD_MID
        # 两行文字条
        if in_rounded_rect(x, y, 44, 52, 70, 57, 2.5) or in_rounded_rect(x, y, 44, 64, 62, 69, 2.5):
            color = FOLD_MID
    # 对勾圆章
    if (x - 80) ** 2 + (y - 86) ** 2 <= 20 * 20:
        color = BLUE
        d = min(seg_dist(x, y, 70, 86, 77, 93), seg_dist(x, y, 77, 93, 91, 79))
        if d <= 3.0:
            color = WHITE
    return (color[0], color[1], color[2], 255)


def render():
    rows = []
    step = UNIT / SIZE
    offsets = [(i + 0.5) / SS for i in range(SS)]
    for py in range(SIZE):
        row = bytearray()
        for px in range(SIZE):
            acc = [0, 0, 0, 0]
            for oy in offsets:
                for ox in offsets:
                    r, g, b, a = sample((px + ox) * step, (py + oy) * step)
                    acc[0] += r * a
                    acc[1] += g * a
                    acc[2] += b * a
                    acc[3] += a
            if acc[3] == 0:
                row += bytes((0, 0, 0, 0))
            else:
                row += bytes((round(acc[0] / acc[3]), round(acc[1] / acc[3]),
                              round(acc[2] / acc[3]), round(acc[3] / (SS * SS))))
        rows.append(bytes(row))
    return rows


def png_bytes(rows):
    def chunk(tag, data):
        body = tag + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)

    raw = b"".join(b"\x00" + r for r in rows)
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", struct.pack(">IIBBBBB", SIZE, SIZE, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 9))
            + chunk(b"IEND", b""))


def main() -> int:
    ap = argparse.ArgumentParser(description="生成 BidMaster 图标 PNG")
    ap.add_argument("--check", action="store_true", help="只校验，不写入")
    args = ap.parse_args()

    repo = Path(__file__).resolve().parent.parent
    out = repo / "plugins" / "bidmaster" / "icon.png"
    data = png_bytes(render())

    if args.check:
        if not out.is_file():
            print(f"✗ 缺少 {out}")
            return 1
        if out.read_bytes() != data:
            print(f"✗ {out} 与脚本输出不一致，请重新运行 python tools/make_icon.py")
            return 1
        print(f"✓ {out} 与脚本输出一致（{len(data)} 字节）")
        return 0

    out.write_bytes(data)
    print(f"✓ 已写入 {out}（{len(data)} 字节，{SIZE}x{SIZE}）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
