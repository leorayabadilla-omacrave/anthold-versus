"""Packs every knight's walking parts (body, thigh, shin, boot) into versus.html as WALK_RIG, sized and lined up with the knight's own
ready stance, and sets WALK_STEP to the ground one cycle covers. Run from the repo root: python tools/rig/export_walks.py"""
import sys, re, json, base64, io, numpy as np, cv2
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
sys.path.insert(0, "tools/rig"); from walk import Walker, ang
F = "versus.html"; R = 2.0; KC = 100  # R: part pixels per sheet-cell pixel
html = open(F, encoding="utf8").read(); CF = json.load(open("tools/rig/walks.json"))
fl = re.search(r"const ANIM_FLIP=\{(.*?)\};", html, re.S).group(1); FLIP = {k: json.loads(v) for k, v in re.findall(r"(\w+):(\[[\d,]*\])", fl)}
i0 = html.index("const ANIM_PNG={")
def sheet(k):
    m = re.search(r'[,{]"?' + k + r'"?:\{y:(\d+),h:(\d+),.*?base64,([^"]+)"', html[i0:]); return int(m[1]), int(m[2]), Image.open(io.BytesIO(base64.b64decode(m[3]))).convert("RGBA")
def stance(k, y, sh):  # middle of the ready stance's feet, in cell px: the walker's hips go over it, so a knight doesn't slide sideways when a fight starts
    c = sh.crop((0, 112, 144, 224)); c = c.transpose(Image.FLIP_LEFT_RIGHT) if 1 in FLIP.get(k, []) else c
    a = np.where((np.asarray(c)[max(0, y - 9):y + 1, :, 3] > 90).any(0))[0]; return min(84, max(60, (a[0] + a[-1]) / 2))
def one(k):
    y, h, sh = sheet(k); w = Walker(Image.open(f"knights/walk-cut/{k}.png"), CF[k]); s = h / 480; dx = stance(k, y, sh) - sum(w.c["hips"]) / 2 * s; z = s * R
    X = lambda x: round((x * s + dx - 72) * R, 2); Y = lambda v: round((v - 650) * z, 2); P = lambda p: [X(p[0]), Y(p[1])]; N = lambda v: round(float(v) * z, 2)
    parts = []
    for n, a in (("body", w.body), ("thigh", w.thigh), ("shin", w.shin), ("boot", w.boot)):
        al = a[..., 3:]; st = np.dstack([np.where(al > 0, a[..., :3] * 255 / np.maximum(al, 1e-3), 0), al]).clip(0, 255).astype(np.uint8)
        pm = Image.fromarray(a.clip(0, 255).astype(np.uint8), "RGBA"); W, H = round(720 * z), round(720 * z)
        sm = np.asarray(pm.resize((W, H), Image.LANCZOS)).astype(np.float32); sa = sm[..., 3:]; sm = np.dstack([np.where(sa > 0, sm[..., :3] * 255 / np.maximum(sa, 1), 0), sa]).clip(0, 255).astype(np.uint8)
        im = Image.fromarray(sm, "RGBA"); b = im.getchannel("A").point(lambda v: 255 * (v > 8)).getbbox(); b = (max(0, b[0] - 1), max(0, b[1] - 1), b[2] + 1, b[3] + 1); parts.append((im.crop(b), b, 720 * z / W))
    def dark(im): a = np.asarray(im).astype(np.float32).copy(); a[..., :3] *= .62; return Image.fromarray(a.astype(np.uint8), "RGBA")
    ims = [p[0] for p in parts] + [dark(p[0]) for p in parts[1:]]; AW = max(ims[0].width, sum(i.width + 2 for i in ims[1:])); AH = ims[0].height + 2 + max(i.height for i in ims[1:])
    at = Image.new("RGBA", (AW, AH)); pos = [(0, 0)]; at.paste(ims[0], (0, 0)); x = 0
    for im in ims[1:]: at.paste(im, (x, ims[0].height + 2)); pos.append((x, ims[0].height + 2)); x += im.width + 2
    buf = io.BytesIO(); at.save(buf, "WEBP", quality=88, alpha_quality=95, method=6)
    rect = []
    for n, im in enumerate(ims):
        b = parts[n if n < 4 else n - 3][1]; rect.append([*pos[n], im.width, im.height, round(b[0] + (dx - 72) * R, 2), round(b[1] - 650 * z, 2)])
    c = w.c; cx = sum(c["hips"]) / 2
    d = dict(r=rect, th=[P(w.th[0]), P(w.th[1])], kn=P(w.knee), an=P(w.ank), l1=N(w.l1), l2=N(w.l2), k=round(float(w.k1), 3), hip=[X(v) for v in c["hips"]], hy=Y(c["hipy"]), st=N(w.stride), li=N(w.lift), ah=N(w.ah), tip=c.get("tip", 0))
    d["u"] = "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode()
    step = w.stride / .6 * s * 3.5 * KC / (2.4 * h); return k, d, round(step, 1), dx, s, h, len(buf.getvalue())
if __name__ == "__main__":
    with ThreadPoolExecutor(6) as ex: res = list(ex.map(one, sorted(CF)))
    for k, d, st, dx, s, h, n in res: print(k,  "scale %.3f" % s, "cell h", h, "step", st, n)
    rig = "const WALK_RIG={" + ",".join(k + ":" + re.sub(r'"(\w+)":', r"\1:", json.dumps(d, separators=(",", ":"))) for k, d, *_ in res) + "};\n"
    html = re.sub(r"^const WALK_RIG=\{.*\};\r?\n", "", html, flags=re.M)
    m = re.search(r"^const WALK_STEP=\{.*?\}", html, re.M); html = html[:m.start()] + rig + "const WALK_STEP=" + json.dumps({r[0]: r[2] for r in res}, separators=(",", ":")) + html[m.end():]
    open(F, "w", encoding="utf8", newline="").write(html); print("total KB", sum(r[6] for r in res) // 1024)
