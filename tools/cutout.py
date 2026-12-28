#!/usr/bin/env python3
"""Turn raw generated art into engine-ready layers.

  *  fg_*.png  (character on flat green)  -> transparent WebP + cream sticker outline
  *  everything else (backgrounds)        -> 1080px-wide WebP

usage: python3 tools/cutout.py art assets/cliff-young
"""
import sys, glob, os
import numpy as np
from PIL import Image, ImageFilter


def key_green(im):
    a = np.asarray(im.convert("RGB")).astype(np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    greenness = g - np.maximum(r, b)
    alpha = np.clip((90 - greenness) / 60, 0, 1)
    # despill: never let green exceed the other channels on the edges
    g2 = np.where(greenness > 0, np.maximum(r, b), g)
    rgba = np.dstack([r, g2, b, alpha * 255]).astype(np.uint8)
    return Image.fromarray(rgba, "RGBA")


def sticker(im, px=7, color=(255, 244, 222)):
    pad = px * 3
    base = Image.new("RGBA", (im.width + pad * 2, im.height + pad * 2))
    base.paste(im, (pad, pad))
    alpha = base.getchannel("A").point(lambda v: 255 if v > 127 else 0)
    grown = alpha.filter(ImageFilter.MaxFilter(px * 2 + 1)).filter(ImageFilter.GaussianBlur(1.2))
    out = Image.new("RGBA", base.size, color + (0,))
    out.putalpha(grown)
    out.alpha_composite(base)
    return out


def main(src, dst):
    os.makedirs(dst, exist_ok=True)
    for path in sorted(glob.glob(os.path.join(src, "*"))):
        name = os.path.splitext(os.path.basename(path))[0]
        if name == "avatar":
            continue
        im = Image.open(path)
        if name.startswith("fg_"):
            cut = key_green(im)
            box = cut.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox()
            cut = cut.crop(box)
            if cut.height > 1300:
                cut = cut.resize((round(cut.width * 1300 / cut.height), 1300), Image.LANCZOS)
            out = sticker(cut)
            out.save(os.path.join(dst, name + ".webp"), quality=88, method=6)
        else:
            im = im.convert("RGB")
            if im.width < 1080:
                im = im.resize((1080, round(im.height * 1080 / im.width)), Image.LANCZOS)
                im = im.filter(ImageFilter.UnsharpMask(radius=1.4, percent=60))
            im.save(os.path.join(dst, name + ".webp"), quality=80, method=6)
        print("ok", name)


if __name__ == "__main__":
    main(*sys.argv[1:3])
