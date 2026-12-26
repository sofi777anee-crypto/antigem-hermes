#!/usr/bin/env python3
"""Original AgentX artwork: violet background, cyan gem, centered white X."""
from pathlib import Path
import sys
from PIL import Image, ImageDraw

res = Path(sys.argv[1]) / "app/src/main/res"
size = 1024
image = Image.new("RGBA", (size, size))
draw = ImageDraw.Draw(image)
for y in range(size):
    t = y / (size - 1)
    color = tuple(round(a + (b - a) * t) for a, b in zip((36, 22, 83), (117, 45, 192)))
    draw.line((0, y, size, y), fill=color + (255,))
draw.polygon([(512, 230), (760, 512), (512, 794), (264, 512)], fill="#55E2F2")
draw.polygon([(512, 230), (760, 512), (512, 794)], fill="#9E80FF")
draw.line([(512, 230), (760, 512), (512, 794), (264, 512), (512, 230)], fill="#D5F9FF", width=16)
for points in ((430, 424, 594, 600), (594, 424, 430, 600)):
    draw.line(points, fill="white", width=54)
    for x, y in ((points[0], points[1]), (points[2], points[3])):
        draw.ellipse((x-27, y-27, x+27, y+27), fill="white")

for density, n in (("mdpi", 48), ("hdpi", 72), ("xhdpi", 96), ("xxhdpi", 144), ("xxxhdpi", 192)):
    folder = res / f"mipmap-{density}"
    folder.mkdir(parents=True, exist_ok=True)
    for name, circular in (("ic_launcher", False), ("ic_launcher_round", True)):
        mask = Image.new("L", (size, size))
        pen = ImageDraw.Draw(mask)
        if circular:
            pen.ellipse((0, 0, size-1, size-1), fill=255)
        else:
            pen.rounded_rectangle((0, 0, size-1, size-1), radius=210, fill=255)
        icon = image.copy()
        icon.putalpha(mask)
        icon.resize((n, n), Image.Resampling.LANCZOS).save(folder / f"{name}.png")

# Both adaptive layers must be VectorDrawables: the app also draws the launcher icon in Compose with
# painterResource(), which rejects <shape>/layer-list XML ("Only VectorDrawables and rasterized asset types
# are supported"). A solid deep-violet vector background keeps that path safe.
(res / "drawable/ic_launcher_background.xml").write_text('''<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="108dp" android:height="108dp" android:viewportWidth="108" android:viewportHeight="108">
    <path android:fillColor="#3A1A73" android:pathData="M0,0h108v108h-108z" />
    <path android:fillColor="#55209C" android:pathData="M0,54 L108,108 L0,108 Z" />
</vector>\n''')
(res / "drawable/ic_launcher_foreground.xml").write_text('''<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="108dp" android:height="108dp" android:viewportWidth="108" android:viewportHeight="108">
    <path android:fillColor="#55E2F2" android:pathData="M54,26 L79,54 L54,82 L29,54 Z" />
    <path android:fillColor="#9E80FF" android:pathData="M54,26 L79,54 L54,82 Z" />
    <path android:fillColor="#00000000" android:strokeColor="#D5F9FF" android:strokeWidth="1.6" android:pathData="M54,26 L79,54 L54,82 L29,54 Z" />
    <path android:fillColor="#00000000" android:strokeColor="#FFFFFF" android:strokeWidth="5.4" android:strokeLineCap="round" android:pathData="M45.5,45 L62.5,63 M62.5,45 L45.5,63" />
</vector>\n''')
for name in ("ic_launcher", "ic_launcher_round"):
    (res / f"mipmap-anydpi-v26/{name}.xml").write_text('''<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@drawable/ic_launcher_background" />
    <foreground android:drawable="@drawable/ic_launcher_foreground" />
</adaptive-icon>\n''')
image.save(Path(sys.argv[1]) / "agentx-icon-preview.png")
print("AgentX launcher icons generated")
