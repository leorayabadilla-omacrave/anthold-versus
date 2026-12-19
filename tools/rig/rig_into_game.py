"""Replace one knight's walk row in versus.html with bone-rig frames. Usage: python rig_into_game.py <species> <config.json>
config: source (high-res left-facing frame), joints, prop polygon, belt_y. Prints the new WALK_STEP."""
import sys, re, json, base64, io, math
from PIL import Image
sys.path.insert(0, "tools/rig"); from rig import Rig
F = "versus.html"  # run from the repo root
sp, cfgp = sys.argv[1], sys.argv[2]; cfg = json.load(open(cfgp))
html = open(F, encoding="utf8").read()
m = re.search(r'\b' + sp + r':\{y:(\d+),h:(\d+),wx:\[[^\]]*\],u:"data:image/webp;base64,([A-Za-z0-9+/=]+)"', html)
ay, ah, b64 = int(m.group(1)), int(m.group(2)), m.group(3)
sheet = Image.open(io.BytesIO(base64.b64decode(b64))).convert("RGBA"); C, CH = 144, 112
src = Image.open(cfg["source"]).convert("RGBA")
rig = Rig(src, cfg["joints"], cfg.get("prop"), cfg["belt_y"], cfg.get("swing", 26), cfg.get("knee", 58))
cell0 = sheet.crop((0, 0, C, CH)); gb = cell0.getchannel("A").point(lambda v: 255 * (v > 40)).getbbox()
sb = src.getchannel("A").point(lambda v: 255 * (v > 40)).getbbox()
s = (gb[3] - gb[1]) / (sb[3] - sb[1])  # cell px per source px, matched on height; feet to feet, left to left
ox, oy = gb[0] - sb[0] * s, gb[3] - sb[3] * s
pad = 40; frames = []
for i in range(8):
    im, _ = rig.render(i / 8, pad)
    w, h = round(im.width * s), round(im.height * s)
    sm = im.resize((w, h), Image.LANCZOS)
    cell = Image.new("RGBA", (C, CH), (0, 0, 0, 0)); cell.alpha_composite(sm, (round(ox - pad * s), round(oy - pad * s))) if ox - pad * s >= 0 and oy - pad * s >= 0 else cell.paste(sm, (round(ox - pad * s), round(oy - pad * s)), sm)
    frames.append(cell)
for i, c in enumerate(frames):
    sheet.paste(Image.new("RGBA", (C, CH), (0, 0, 0, 0)), (i * C, 0)); sheet.paste(c, (i * C, 0))
buf = io.BytesIO(); sheet.save(buf, "WEBP", lossless=True, quality=100, method=6); nb = base64.b64encode(buf.getvalue()).decode()
html = html.replace(b64, nb, 1)
html = re.sub(r'(\b' + sp + r':\{y:\d+,h:\d+,wx:)\[[^\]]*\]', r'\g<1>[0,0,0,0,0,0,0,0]', html, 1)  # rig frames are already lined up on the body
step = rig.stride() * s * 3.5 * 100 / (2.4 * ah)  # world px per cycle at the game's knight scale, before the size factor
html = re.sub(r'(WALK_STEP=\{[^}]*"' + sp + r'":)\d+', lambda mm: mm.group(1) + str(round(step)), html, 1)
open(F, "w", encoding="utf8", newline="").write(html)
strip = Image.new("RGBA", (C * 8, CH), (235, 226, 192, 255))
for i, c in enumerate(frames): strip.alpha_composite(c, (i * C, 0))
strip.save("tools/rig/%s-walk-row.png" % sp); print(sp, "scale %.3f" % s, "WALK_STEP", round(step))
