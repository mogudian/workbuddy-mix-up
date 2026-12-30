# /// script
# dependencies = ["Pillow>=10"]
# ///
"""Reversible Gilbert pixel permutation for static images."""
import argparse
import math
import sys
from array import array
from pathlib import Path

from PIL import Image, ImageOps


def curve(width, height):
    order = array("I")

    def visit(start, w, h, a, b):
        # a and b are signed row-major strides along the local axes.
        if min(w, h) == 1:
            step = a if h == 1 else b
            order.extend(range(start, start + w * h * step, step))
            return
        # The reference floors signed vector components before taking abs.
        u = (w + (a < 0)) // 2
        v = (h + (b < 0)) // 2
        if 2 * w > 3 * h:
            u += u % 2
            visit(start, u, h, a, b)
            visit(start + u * a, w - u, h, a, b)
        else:
            if h > 2:
                v += v % 2
            visit(start, v, u, b, a)
            visit(start + v * b, w, h - v, a, b)
            corner = start + (w - 1) * a + (v - 1) * b
            visit(corner, v, w - u, -b, -a)

    if width >= height:
        visit(0, width, height, 1, width)
    else:
        visit(0, height, width, width, 1)
    return order


def transform(image, decode=False):
    order = curve(*image.size)
    n = len(order)
    offset = math.floor((math.sqrt(5) - 1) / 2 * n + 0.5)
    if decode:
        offset = -offset
    src = memoryview(image.convert("RGBA").tobytes()).cast("I")
    dst = memoryview(bytearray(n * 4)).cast("I")
    for i, pos in enumerate(order):
        dst[order[(i + offset) % n]] = src[pos]
    return Image.frombytes("RGBA", image.size, dst.tobytes())


def default_output(mode, source):
    folder, suffix = ("混淆", "mixed") if mode == "encode" else ("解混淆", "restored")
    directory = Path.cwd() / "output" / folder
    stem = f"{source.stem}-{suffix}"
    path = directory / f"{stem}.png"
    number = 2
    while path.exists() or path.is_symlink():
        path = directory / f"{stem}-{number}.png"
        number += 1
    return path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["encode", "decode"])
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path, nargs="?",
                        help="指定 PNG 文件名，默认保存到当前目录的 output/混淆 或 output/解混淆")
    args = parser.parse_args()
    out = args.output or default_output(args.mode, args.source)
    if out.suffix.lower() != ".png" or out.exists():
        parser.error("请使用尚不存在的 .png 输出路径")
    try:
        with Image.open(args.source) as img:
            if getattr(img, "n_frames", 1) != 1:
                parser.error("仅支持单帧图片")
            if max(img.size) > 4000 or math.prod(img.size) > 8000000:
                print("保留原尺寸。参考网站会缩小此图，请在本地还原。", file=sys.stderr)
            result = transform(ImageOps.exif_transpose(img), args.mode == "decode")
            out.parent.mkdir(parents=True, exist_ok=True)
            with out.open("xb") as stream:
                result.save(stream, "PNG", icc_profile=img.info.get("icc_profile")
                            if img.mode in ("RGB", "RGBA") else None)
    except (OSError, ValueError, Image.DecompressionBombError) as exc:
        parser.error(str(exc))
    print(out.resolve())


if __name__ == "__main__":
    main()
