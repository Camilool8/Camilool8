#!/usr/bin/env python3
"""Draw assets/header-{dark,light}.svg in the cjoga.cloud brand.

GitHub shows README images without web fonts, so the text is drawn as Mona
Sans outlines. The satellite's orbit is CSS, and stops for visitors who ask
for reduced motion.

Usage: python3 scripts/build-header.py [path to mona-sans-latin.woff2]
Needs: pip install fonttools brotli
"""
import random
import sys
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = Path(__file__).resolve().parent.parent
FONT = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT.parent / "cjoga-portfolio/public/fonts/mona-sans-latin.woff2"
W, H = 1200, 340

# Same values as cjoga-portfolio/scripts/brand/tokens.css.
THEMES = {
    "dark": dict(ground="#06080d", ink="#e2e8f0", muted="#94a3b8", accent="#64ffda", edge="#1a2332", star="#e2e8f0"),
    "light": dict(ground="#f3f6fa", ink="#0f172a", muted="#475569", accent="#0e7490", edge="#d5dde8", star="#64748b"),
}


def font(weight):
    f = TTFont(FONT)
    axes = {a.axisTag: a.defaultValue for a in f["fvar"].axes}
    axes["wght"] = weight
    return instantiateVariableFont(f, axes)


def text(f, s, x, y, size, fill, tracking=0.0):
    scale = size / f["head"].unitsPerEm
    glyphs, cmap, hmtx = f.getGlyphSet(), f.getBestCmap(), f["hmtx"]
    pen = SVGPathPen(glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    for ch in s:
        name = cmap[ord(ch)]
        glyphs[name].draw(TransformPen(pen, (scale, 0, 0, -scale, x, y)))
        x += hmtx[name][0] * scale + tracking * size
    return f'<path fill="{fill}" d="{pen.getCommands()}"/>', x


def header(t, bold, semi, regular):
    rng = random.Random(1729)
    stars = "".join(
        f'<circle cx="{rng.uniform(560, 1180):.0f}" cy="{rng.uniform(14, 230):.0f}" r="{rng.uniform(.6, 1.6):.1f}" opacity="{rng.uniform(.25, .7):.2f}"/>'
        for _ in range(46)
    )
    word, _ = text(semi, "cjoga.cloud", 118, 79, 25, t["ink"], -0.01)
    name, _ = text(bold, "José Camilo Joga Guerrero", 56, 189, 62, t["ink"], -0.03)
    role, _ = text(semi, "Platform & DevOps Engineer", 56, 239, 29, t["accent"], -0.01)
    line, _ = text(regular, "Kubernetes platforms on AWS and Azure, and open-source tools to learn them.", 56, 282, 22, t["muted"])
    # Planet limb and its orbit, as on the site's social cards.
    cx, cy, r, orbit = 1070, 560, 300, 342
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="José Camilo Joga Guerrero, Platform &amp; DevOps Engineer">
<style>
.sat{{transform-origin:{cx}px {cy}px;transform:rotate(-6deg);animation:orbit 30s ease-in-out infinite alternate}}
@keyframes orbit{{from{{transform:rotate(-26deg)}}to{{transform:rotate(20deg)}}}}
@media (prefers-reduced-motion:reduce){{.sat{{animation:none}}}}
</style>
<defs>
<clipPath id="c"><rect width="{W}" height="{H}" rx="16"/></clipPath>
<linearGradient id="p" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#14263d"/><stop offset=".35" stop-color="#06080d"/></linearGradient>
<linearGradient id="o" x1="{cx - orbit}" x2="{cx + orbit}" y1="0" y2="0" gradientUnits="userSpaceOnUse"><stop stop-color="{t['accent']}" stop-opacity="0"/><stop offset=".45" stop-color="{t['accent']}" stop-opacity=".45"/><stop offset="1" stop-color="{t['accent']}" stop-opacity=".1"/></linearGradient>
</defs>
<g clip-path="url(#c)">
<rect width="{W}" height="{H}" fill="{t['ground']}"/>
<g fill="{t['star']}">{stars}</g>
<circle cx="{cx}" cy="{cy}" r="{orbit}" fill="none" stroke="url(#o)" stroke-width="1.5"/>
<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#p)" stroke="{t['accent']}" stroke-width="2.5"/>
<g class="sat"><circle cx="{cx}" cy="{cy - orbit}" r="6" fill="{t['accent']}"/></g>
<g transform="translate(56 48) scale(.1758)"><rect width="256" height="256" rx="58" fill="#0b0f1a"/><path d="M182.97 168.67A70 70 0 1 1 182.97 87.33" fill="none" stroke="#64ffda" stroke-width="28" stroke-linecap="round"/><circle cx="196" cy="128" r="17" fill="#64ffda"/></g>
{word}{name}{role}{line}
</g>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="15.5" fill="none" stroke="{t['edge']}"/>
</svg>
'''


if __name__ == "__main__":
    fonts = font(750), font(600), font(400)
    for theme, tokens in THEMES.items():
        out = ROOT / "assets" / f"header-{theme}.svg"
        out.write_text(header(tokens, *fonts))
        print(out.relative_to(ROOT), f"{out.stat().st_size / 1024:.0f} KB")
