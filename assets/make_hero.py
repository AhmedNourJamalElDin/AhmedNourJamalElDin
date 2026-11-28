"""Generate hero-dark.svg and hero-light.svg. Text is converted to paths, so edit text here, not in the SVGs.
Usage: pip install fonttools uharfbuzz; python assets/make_hero.py assets  (needs Amiri and Cairo fonts)."""
import math, sys
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

OUT = sys.argv[1]
AMIRI = "/usr/share/fonts/TTF/Amiri-Bold.ttf"
CAIRO_SB = "/usr/share/fonts/ttf-cairo/Cairo-SemiBold.ttf"
CAIRO_R = "/usr/share/fonts/ttf-cairo/Cairo-Regular.ttf"


def text_path(font_file, text, size, x, baseline):
    """Shape text with HarfBuzz and return (svg path d, advance width)."""
    blob = hb.Blob.from_file_path(font_file)
    face = hb.Face(blob)
    font = hb.Font(face)
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font, buf, {"kern": True, "liga": True})
    tt = TTFont(font_file)
    gs = tt.getGlyphSet()
    order = tt.getGlyphOrder()
    scale = size / tt["head"].unitsPerEm
    pen = SVGPathPen(gs)
    cx = 0
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        name = order[info.codepoint]
        ox = x + (cx + pos.x_offset) * scale
        oy = baseline - pos.y_offset * scale
        gs[name].draw(TransformPen(pen, (scale, 0, 0, -scale, ox, oy)))
        cx += pos.x_advance
    return pen.getCommands(), cx * scale


THEMES = {
    "dark": dict(bg="#0D2240", line="#D4A84B", faint="#2A4A73", node="#3CC4B9",
                 title="#F2EEE3", sub="#C9D3E1", muted="#8FA5C2"),
    "light": dict(bg="#F1F5F9", line="#A87B1C", faint="#C9D4E2", node="#0F8F86",
                  title="#0D2240", sub="#23416A", muted="#55708F"),
}

W, H = 1200, 360
CX, CY, R = 190, 180, 132
tips = [(CX + R * math.cos(math.radians(-90 + 45 * k)), CY + R * math.sin(math.radians(-90 + 45 * k))) for k in range(8)]


def poly(points):
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in points) + " Z"


star = poly([tips[(i * 3) % 8] for i in range(8)])           # {8/3} star
sq1 = poly([tips[i] for i in (0, 2, 4, 6)])                   # two squares = {8/2}
sq2 = poly([tips[i] for i in (1, 3, 5, 7)])

# Text block
TX = 430
ar_d, _ = text_path(AMIRI, "أحمد نور جمال الدين", 76, TX, 128)
en_d, _ = text_path(CAIRO_SB, "Ahmed Nour Jamal El-Din", 34, TX, 190)
l1_d, _ = text_path(CAIRO_R, "Muslim. Product engineer at XOnBoard.", 23, TX, 248)
l2_d, _ = text_path(CAIRO_R, "Software architecture, IoT over MQTT, AI chatbots and Web3.", 20, TX, 290)

# Packets: broker (centre) publishes to one device at a time, devices answer back
CYCLE = 12  # seconds for all 8 devices
packets, blinks = [], []
for k, (x, y) in enumerate(tips):
    start, end = k / 8, k / 8 + 0.06
    kt = f"0;{start:.3f};{end:.3f};1"
    packets.append(
        f'<circle class="pkt" r="4"><animateMotion dur="{CYCLE}s" begin="2.4s" repeatCount="indefinite" '
        f'path="M{CX},{CY} L{x:.1f},{y:.1f}" keyPoints="0;0;1;1" keyTimes="{kt}" calcMode="linear"/>'
        f'<animate attributeName="opacity" dur="{CYCLE}s" begin="2.4s" repeatCount="indefinite" '
        f'values="0;1;1;0" keyTimes="{kt}"/></circle>')
    blinks.append(
        f'<circle class="node" cx="{x:.1f}" cy="{y:.1f}" r="6" style="animation-delay:{1.4 + k * 0.08:.2f}s">'
        f'<animate attributeName="r" dur="{CYCLE}s" begin="2.4s" repeatCount="indefinite" '
        f'values="6;6;10;6;6" keyTimes="0;{end:.3f};{end + 0.015:.3f};{end + 0.04:.3f};1"/></circle>')

spokes = "".join(f'<line x1="{CX}" y1="{CY}" x2="{x:.1f}" y2="{y:.1f}"/>' for x, y in tips)

for name, t in THEMES.items():
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t">
<title id="t">Ahmed Nour Jamal El-Din. Muslim. Product engineer at XOnBoard.</title>
<style>
.draw{{fill:none;stroke:{t["line"]};stroke-width:2;stroke-linejoin:round;stroke-dasharray:1;stroke-dashoffset:1;animation:draw 1.6s cubic-bezier(.6,0,.2,1) forwards}}
.d2{{animation-delay:.25s}} .d3{{animation-delay:.5s}}
.ring{{fill:none;stroke:{t["faint"]};stroke-width:1.5;stroke-dasharray:3 7}}
.spokes line{{stroke:{t["faint"]};stroke-width:1.2}}
.node{{fill:{t["bg"]};stroke:{t["node"]};stroke-width:2.5;opacity:0;animation:fade .4s ease-out forwards}}
.hub{{fill:{t["node"]};opacity:0;animation:fade .4s ease-out 1.3s forwards}}
.pkt{{fill:{t["node"]};opacity:0}}
.txt{{opacity:0;animation:rise .9s cubic-bezier(.2,.7,.2,1) forwards}}
@keyframes draw{{to{{stroke-dashoffset:0}}}}
@keyframes fade{{to{{opacity:1}}}}
@keyframes rise{{from{{opacity:0;transform:translateY(10px)}}to{{opacity:1;transform:none}}}}
@media (prefers-reduced-motion:reduce){{
 .draw,.node,.hub,.txt{{animation:none;opacity:1;stroke-dashoffset:0}}
 .pkt{{display:none}}
}}
</style>
<rect width="{W}" height="{H}" rx="18" fill="{t["bg"]}"/>
<circle class="ring" cx="{CX}" cy="{CY}" r="{R + 22}"/>
<g class="spokes">{spokes}</g>
<path class="draw" pathLength="1" d="{sq1}"/>
<path class="draw d2" pathLength="1" d="{sq2}"/>
<path class="draw d3" pathLength="1" d="{star}"/>
{"".join(packets)}
{"".join(blinks)}
<circle class="hub" cx="{CX}" cy="{CY}" r="9"/>
<path class="txt" style="animation-delay:.9s" fill="{t["title"]}" d="{ar_d}"/>
<path class="txt" style="animation-delay:1.1s" fill="{t["line"]}" d="{en_d}"/>
<path class="txt" style="animation-delay:1.3s" fill="{t["sub"]}" d="{l1_d}"/>
<path class="txt" style="animation-delay:1.45s" fill="{t["muted"]}" d="{l2_d}"/>
</svg>
'''
    open(f"{OUT}/hero-{name}.svg", "w").write(svg)
    print(name, len(svg))
