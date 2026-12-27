#!/usr/bin/env python3
"""Original Ethos Agent artwork: a hand holding a young sprout — care for what grows, on a deep-emerald ground."""
from pathlib import Path
import math
import sys
from PIL import Image, ImageDraw

res = Path(sys.argv[1]) / "app/src/main/res"
size = 1024
S = size / 108.0  # the 108-unit grid of the vector layers, as pixels

image = Image.new("RGBA", (size, size))
draw = ImageDraw.Draw(image)
# background: deep emerald, lighter at the top
for y in range(size):
    t = y / (size - 1)
    color = tuple(round(a + (b - a) * t) for a, b in zip((16, 78, 60), (8, 40, 34)))
    draw.line((0, y, size, y), fill=color + (255,))
# a soft glow behind the sprout
glow = Image.new("RGBA", (size, size), (0, 0, 0, 0))
gd = ImageDraw.Draw(glow)
for r, a in ((300, 26), (230, 30), (170, 34)):
    gd.ellipse((512 - r, 470 - r, 512 + r, 470 + r), fill=(110, 231, 183, a))
image.alpha_composite(glow)

MINT = "#A7F3D0"
GREEN = "#34D399"
GREEN_DARK = "#0F9F6E"
LEAF = "#6EE7B7"
SKIN = "#FDE9D3"


def px(x, y):
    return (x * S, y * S)


# stem
draw.line([px(54, 66), px(54, 46)], fill=MINT, width=round(4.2 * S), joint="curve")
# left leaf
draw.polygon([px(54, 52), px(38, 42), px(34, 28), px(50, 36)], fill=LEAF)
# right leaf
draw.polygon([px(54, 50), px(70, 38), px(74, 24), px(58, 34)], fill=GREEN)
# leaf veins
draw.line([px(52, 49), px(38, 31)], fill=GREEN_DARK, width=round(1.1 * S))
draw.line([px(56, 47), px(71, 27)], fill=GREEN_DARK, width=round(1.1 * S))

# the hand: a palm cupping the stem, fingers as rounded bars, a thumb across
hand = [
    # palm
    [(40, 70), (68, 70), (72, 88), (54, 96), (36, 88)],
]
for poly in hand:
    draw.polygon([px(x, y) for x, y in poly], fill=SKIN)
# fingers (rounded)
for i, fx in enumerate((42, 50, 58, 66)):
    top = 66 - (6 if i in (1, 2) else 3)
    draw.rounded_rectangle(
        (fx * S - 3.6 * S, top * S, fx * S + 3.6 * S, 74 * S), radius=3.4 * S, fill=SKIN
    )
# thumb across the palm
draw.rounded_rectangle((34 * S, 70 * S, 58 * S, 76.5 * S), radius=3.2 * S, fill="#F6DCC0")
# wrist
draw.rounded_rectangle((46 * S, 86 * S, 62 * S, 100 * S), radius=4 * S, fill=SKIN)


def circle_mask(circular):
    mask = Image.new("L", (size, size))
    pen = ImageDraw.Draw(mask)
    if circular:
        pen.ellipse((0, 0, size - 1, size - 1), fill=255)
    else:
        pen.rounded_rectangle((0, 0, size - 1, size - 1), radius=234, fill=255)
    return mask


for density, n in (("mdpi", 48), ("hdpi", 72), ("xhdpi", 96), ("xxhdpi", 144), ("xxxhdpi", 192)):
    folder = res / f"mipmap-{density}"
    folder.mkdir(parents=True, exist_ok=True)
    for name, circular in (("ic_launcher", False), ("ic_launcher_round", True)):
        icon = image.copy()
        icon.putalpha(circle_mask(circular))
        icon.resize((n, n), Image.Resampling.LANCZOS).save(folder / f"{name}.png")

# Both adaptive layers must be VectorDrawables: the app also draws the launcher icon in Compose with
# painterResource(), which rejects <shape>/layer-list XML ("Only VectorDrawables and rasterized asset types
# are supported").
(res / "drawable/ic_launcher_background.xml").write_text('''<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="108dp" android:height="108dp" android:viewportWidth="108" android:viewportHeight="108">
    <path android:fillColor="#0E3B31" android:pathData="M0,0h108v108h-108z" />
    <path android:pathData="M0,0 L108,0 L0,108 Z" android:fillAlpha="0.18">
        <aapt:attr xmlns:aapt="http://schemas.android.com/aapt" name="android:fillColor">
            <gradient android:startX="0" android:startY="0" android:endX="108" android:endY="108" android:startColor="#1E8F6E" android:endColor="#0B2B25" />
        </aapt:attr>
    </path>
</vector>\n''')
(res / "drawable/ic_launcher_foreground.xml").write_text('''<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="108dp" android:height="108dp" android:viewportWidth="108" android:viewportHeight="108">
    <!-- stem -->
    <path android:fillColor="#00000000" android:strokeColor="#A7F3D0" android:strokeWidth="2.6" android:strokeLineCap="round" android:pathData="M54,66 L54,46" />
    <!-- leaves -->
    <path android:fillColor="#6EE7B7" android:pathData="M54,52 L38,42 L34,28 L50,36 Z" />
    <path android:fillColor="#34D399" android:pathData="M54,50 L70,38 L74,24 L58,34 Z" />
    <!-- hand -->
    <path android:fillColor="#FDE9D3" android:pathData="M40,70 L68,70 L72,88 L54,96 L36,88 Z" />
    <path android:fillColor="#FDE9D3" android:pathData="M38.4,60 L45.6,60 L45.6,74 L38.4,74 Z M46.4,57 L53.6,57 L53.6,74 L46.4,74 Z M54.4,57 L61.6,57 L61.6,74 L54.4,74 Z M62.4,60 L69.6,60 L69.6,74 L62.4,74 Z" />
    <path android:fillColor="#F6DCC0" android:pathData="M34,70 L58,70 L58,76.5 L34,76.5 Z" />
    <path android:fillColor="#FDE9D3" android:pathData="M46,86 L62,86 L62,100 L46,100 Z" />
</vector>\n''')
for name in ("ic_launcher", "ic_launcher_round"):
    (res / f"mipmap-anydpi-v26/{name}.xml").write_text('''<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@drawable/ic_launcher_background" />
    <foreground android:drawable="@drawable/ic_launcher_foreground" />
</adaptive-icon>\n''')
image.save(Path(sys.argv[1]) / "ethos-icon-preview.png")
