"""Render README screenshots from the labelled SAMPLE report.

Requires Pillow (dev-only; the agent itself is stdlib-only):
    pip install pillow && python3 tools/make_screenshots.py
All panels share identical left/right edges — one aligned column.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from PIL import Image, ImageDraw, ImageFont  # noqa: E402

from mossscout import agent, memo  # noqa: E402

W, MARGIN = 1200, 64
BG, PANEL, EDGE = (13, 21, 18), (20, 33, 26), (36, 64, 47)
TEXT, MUTED, ACCENT = (232, 242, 236), (159, 196, 174), (47, 158, 99)
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, width):
    lines = []
    for raw in text.split("\n"):
        words, line = raw.split(), ""
        for word in words:
            trial = f"{line} {word}".strip()
            if draw.textlength(trial, font=fnt) <= width:
                line = trial
            else:
                lines.append(line)
                line = word
        lines.append(line)
    return lines


def panel(draw, y, height):
    draw.rounded_rectangle([MARGIN, y, W - MARGIN, y + height], 18,
                           fill=PANEL, outline=EDGE, width=2)
    return y + height


def shot(path, title, subtitle, body):
    probe = ImageDraw.Draw(Image.new("RGB", (W, 10)))
    body_font = font(MONO, 21)
    lines = wrap(probe, body, body_font, W - 2 * MARGIN - 56)
    height = 210 + 64 + len(lines) * 30 + 90
    img = Image.new("RGB", (W, height), BG)
    d = ImageDraw.Draw(img)
    d.text((MARGIN, 48), title, font=font(BOLD, 44), fill=TEXT)
    d.text((MARGIN, 108), subtitle, font=font(FONT, 24), fill=MUTED)
    y = panel(d, 168, 64)
    d.rounded_rectangle([MARGIN + 24, 184, W - MARGIN - 220, 216], 10,
                        outline=EDGE, width=2)
    d.text((MARGIN + 40, 190), "SAMPLE  (demo token)", font=font(FONT, 22), fill=MUTED)
    d.rounded_rectangle([W - MARGIN - 196, 184, W - MARGIN - 24, 216], 10, fill=ACCENT)
    label = "Scout"
    tw = d.textlength(label, font=font(BOLD, 22))
    d.text((W - MARGIN - 110 - tw / 2, 189), label, font=font(BOLD, 22), fill=(255, 255, 255))
    y += 24
    body_h = len(lines) * 30 + 48
    panel(d, y, body_h)
    for i, line in enumerate(lines):
        d.text((MARGIN + 28, y + 24 + i * 30), line, font=body_font, fill=TEXT)
    d.text((MARGIN, y + body_h + 28),
           "Data provided by CoinGecko and Solana RPC · diligence only, not financial advice",
           font=font(FONT, 20), fill=MUTED)
    img.save(path)
    print(path, img.size)


def main():
    out = os.path.join(os.path.dirname(__file__), "..", "docs", "screenshots")
    os.makedirs(out, exist_ok=True)
    report = agent.sample_report()

    def clean(text):  # screenshots show the memo, not its markdown syntax
        return (text.replace("**", "").replace("## ", "").replace("# ", "")
                .replace("> ", "").replace("`", ""))

    en = clean(memo.render(report, "en"))
    idn = clean(memo.render(report, "id"))
    shot(os.path.join(out, "01-web-ui-sample.png"), "MossScout",
         "Solana long-tail due diligence · EN / Bahasa Indonesia", en)
    shot(os.path.join(out, "02-memo-english.png"), "MossScout memo (EN)",
         "Every number carries its source", en)
    shot(os.path.join(out, "03-memo-bahasa-indonesia.png"), "Memo MossScout (ID)",
         "Setiap angka membawa sumbernya", idn)


if __name__ == "__main__":
    main()
