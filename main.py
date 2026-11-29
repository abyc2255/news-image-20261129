"""Sum up 29 November 2026 world news in one image.

Deterministic, offline. Reads nothing from the network, uses no
timestamps and no randomness. Writes /output/entry.png (1024x1024).
Fonts: tries DejaVu / Liberation / Noto, falls back to Pillow's
built-in scalable default font, so it still renders in a bare sandbox.
"""
import os
import textwrap

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = "/output/entry.png"

STORIES = [
    ("01", "EUROPE", "Spain votes in snap election",
     "Spaniards vote in a snap general election, with turnout the highest in 40 years by 6pm.",
     "#C0392B"),
    ("02", "EUROPE", "Zelenskyy offers front-line ceasefire",
     "Ukraine's president says Kyiv is ready to halt fighting along the current front line.",
     "#7D3C98"),
    ("03", "MIDDLE EAST", "Israel unity talks stall",
     "Eisenkot signals no unity government after meeting caretaker PM Netanyahu on 29 November.",
     "#1F618D"),
    ("04", "MIDDLE EAST", "Pakistan to aid Saudi defences",
     "Pakistan says it will send troops to help Saudi Arabia after Houthi attacks.",
     "#117A65"),
    ("05", "ASIA", "Myanmar air raids kill dozens",
     "Air raids kill at least 70 civilians, including children, in Myanmar, reports say.",
     "#B9770E"),
    ("06", "EUROPE", "Migrants reach Crete by boat",
     "About 2,000 migrants arrive in Crete by boat since Friday, Greek officials say.",
     "#2C3E50"),
]


def load_font(bold, size):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
    ]
    for path in candidates:
        try:
            if os.path.exists(path):
                return ImageFont.truetype(path, size)
        except Exception:
            continue
    for attempt in (lambda: ImageFont.load_default(size=size),
                    lambda: ImageFont.load_default()):
        try:
            return attempt()
        except Exception:
            continue
    return None  # ImageDraw.text() without a font uses Pillow's built-in default


def wrap(draw, text, font, max_width):
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=font) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def main():
    img = Image.new("RGB", (W, H), "#F7F3EC")
    d = ImageDraw.Draw(img)

    # Header
    d.rectangle([0, 0, W, 168], fill="#0F2A44")
    d.rectangle([0, 168, W, 176], fill="#E8A317")
    title_font = load_font(True, 62)
    sub_font = load_font(True, 26)
    d.text((48, 28), "WORLD NEWS", font=title_font, fill="white")
    d.text((48, 104), "SUNDAY 29 NOVEMBER 2026  •  SIX STORIES",
           font=sub_font, fill="#F9D976")

    # Cards: 2 columns x 3 rows
    margin, gap = 32, 20
    card_w = (W - margin * 2 - gap) // 2
    card_h = 246
    top0 = 200
    for i, (num, region, headline, summary, color) in enumerate(STORIES):
        col, row = i % 2, i // 2
        x = margin + col * (card_w + gap)
        y = top0 + row * (card_h + gap)
        d.rounded_rectangle([x, y, x + card_w, y + card_h], radius=18, fill="white",
                            outline="#D9D2C4", width=2)
        d.rectangle([x, y, x + card_w, y + 10], fill=color)
        num_font = load_font(True, 34)
        region_font = load_font(True, 20)
        head_font = load_font(True, 28)
        body_font = load_font(False, 22)
        d.text((x + 22, y + 22), num, font=num_font, fill=color)
        d.text((x + 78, y + 30), region, font=region_font, fill="#666666")
        lines = wrap(d, headline, head_font, card_w - 44)
        yy = y + 72
        for line in lines[:2]:
            d.text((x + 22, yy), line, font=head_font, fill="#111111")
            yy += 34
        # Thin divider under the headline, in the story's accent colour.
        d.rectangle([x + 22, yy + 2, x + 66, yy + 6], fill=color)
        blines = wrap(d, summary, body_font, card_w - 44)
        yy += 14
        for line in blines[:3]:
            d.text((x + 22, yy), line, font=body_font, fill="#444444")
            yy += 28

    # Footer
    footer_font = load_font(True, 22)
    d.text((48, H - 44), "29 NOV 2026  •  WORLD NEWS IN ONE IMAGE  •  SIX STORIES",
           font=footer_font, fill="#0F2A44")

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    try:
        img.save(OUT, format="PNG", optimize=True)
    except Exception:
        img.save(OUT, format="PNG")


if __name__ == "__main__":
    main()
