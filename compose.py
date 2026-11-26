#!/usr/bin/env python3
"""Compose the 1024x1024 front-page image for 25 November 2026 world news.
Photos are AI-generated news-style images (no text in them); all headlines
and captions are rendered here with real fonts so every word is exact.
Deterministic: same inputs -> same bytes. Layout tracks y dynamically so
nothing is clipped at the bottom edge.
Build-time only: assets/ (the four source photos) are not shipped in this
repository; the finished image is embedded in main.ts as base64.
"""
from PIL import Image, ImageDraw, ImageFont, ImageOps

W, H = 1024, 1024
BG = (248, 244, 236)
INK = (18, 18, 18)
RED = (158, 22, 22)
GREY = (90, 86, 78)
RULE = (18, 18, 18)

ASSETS = "assets"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit(path, w, h):
    im = Image.open(path).convert("RGB")
    return ImageOps.fit(im, (w, h), Image.LANCZOS)


def main():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    x0, x1 = 28, W - 28
    y = 22

    # Masthead
    d.text((W // 2, y), "THE WORLD TODAY", font=font(SERIF_B, 56), fill=INK, anchor="ma")
    y += 70
    d.text((W // 2, y), "Wednesday, 25 November 2026", font=font(SANS, 24), fill=INK, anchor="ma")
    y += 36
    d.line([(x0, y), (x1, y)], fill=RULE, width=3)
    y += 12

    # Lead photo: Riyadh tower strike
    lead = fit(f"{ASSETS}/media-generation-riyadh-tower-0-e611dfcf-b225-4b58-97db-12546e558e66.webp", x1 - x0, 250)
    img.paste(lead, (x0, y))
    y += 250 + 10
    f_kick = font(SANS_B, 16)
    d.text((x0, y), "MIDDLE EAST  •  RIYADH", font=f_kick, fill=RED, anchor="la")
    y += 22
    d.text((x0, y), "Houthis hit Riyadh's tallest tower", font=font(SERIF_B, 38), fill=INK, anchor="la")
    y += 48
    f_deck = font(SANS, 19)
    for line in wrap(d, "Second strike on the KAFD landmark in under a week wounds 11.", f_deck, x1 - x0):
        d.text((x0, y), line, font=f_deck, fill=INK, anchor="la")
        y += 24
    y += 8
    d.line([(x0, y), (x1, y)], fill=RULE, width=2)
    y += 12

    # Three stories in a row
    stories = [
        ("media-generation-cyber-breach-0-8a124f79-a0f9-4b1e-b1ef-882f43d07ade.webp",
         "WASHINGTON", "CIA and ODNI hit by cyber breach",
         "Unclassified systems attacked amid wider U.S. security worries."),
        ("media-generation-huawei-court-0-a7391382-d16f-4998-a07b-add65c587524.webp",
         "TECH", "Huawei convicted by U.S. jury",
         "Guilty on Iran sanctions breaches, theft and espionage."),
        ("media-generation-shenzhou-dock-0-d39c4a74-001d-44a9-aff3-6f551265a47c.webp",
         "SPACE", "Shenzhou-24 docks with first foreign astronaut",
         "Pakistani astronaut joins China's space station crew."),
    ]
    col_w = (x1 - x0 - 2 * 16) // 3
    photo_h = 160
    bottoms = []
    for i, (fn, kicker, head, cap) in enumerate(stories):
        cx = x0 + i * (col_w + 16)
        ph = fit(f"{ASSETS}/{fn}", col_w, photo_h)
        img.paste(ph, (cx, y))
        cy = y + photo_h + 10
        d.text((cx, cy), kicker, font=f_kick, fill=RED, anchor="la")
        cy += 22
        f_h2 = font(SERIF_B, 20)
        for line in wrap(d, head, f_h2, col_w):
            d.text((cx, cy), line, font=f_h2, fill=INK, anchor="la")
            cy += 24
        cy += 2
        f_cap = font(SANS, 15)
        for line in wrap(d, cap, f_cap, col_w):
            d.text((cx, cy), line, font=f_cap, fill=GREY, anchor="la")
            cy += 18
        bottoms.append(cy)
    y = max(bottoms) + 14
    d.line([(x0, y), (x1, y)], fill=RULE, width=2)
    y += 12

    # Bottom strip: three short headlines
    strip = [
        ("WASHINGTON", "Trump: Iran war funds secured to January"),
        ("TEHRAN", "Iran claims it downed a U.S. MQ-9 drone"),
        ("GAZA", "Hamas security chief killed in Gaza strike"),
    ]
    strip_bottom = y
    for i, (kicker, head) in enumerate(strip):
        cx = x0 + i * (col_w + 16)
        d.text((cx, y), kicker, font=f_kick, fill=RED, anchor="la")
        yy = y + 22
        f_h3 = font(SERIF_B, 18)
        for line in wrap(d, head, f_h3, col_w):
            d.text((cx, yy), line, font=f_h3, fill=INK, anchor="la")
            yy += 23
        strip_bottom = max(strip_bottom, yy)
    y = strip_bottom + 10
    d.line([(x0, y), (x1, y)], fill=RULE, width=2)
    y += 10
    d.text((W // 2, y), "25 November 2026  •  The world in one image", font=font(SANS, 14), fill=GREY, anchor="ma")
    print("bottom edge used:", y + 18, "of", H)

    img.save("entry.png", format="JPEG", quality=88)
    print("saved entry.png")


if __name__ == "__main__":
    main()
