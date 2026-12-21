"""Side-on bodies for the walk: cuts the upper body (head, arms, weapon, wings in one piece) out of the painted walk frames
(knights/imported-art/animations/smooth-2d-v1), puts it in the knight's present colours and packs it into versus.html's WALK_SIDE.
The legs stay the live ones from WALK_RIG. Run from the repo root, after export_big.py:  python tools/rig/export_side.py [preview.png [knights]]"""
import sys, re, json, math, io, base64, glob, numpy as np, cv2
from PIL import Image
from concurrent.futures import ProcessPoolExecutor
A = "knights/imported-art/"; U = 3; Q = 2  # U: working size over the 256 px art; Q: picture pixels per rig unit
LM = json.load(open(A + "full-body-skins-v1/landmarks-512.json")); INK = np.float32([24, 20, 17])
FILE = {m["id"]: m for m in json.load(open(A + "full-body-skins-v1/catalog.json"))}
# what the plain leg cut gets wrong, in 256 px frame coordinates after mirroring: f frame, keep/drop outlines, ink lines (a shaft behind a leg), close: heals speckled paint, z size, turn: see turned(), arm: see arms()
C = json.load(open("tools/rig/side.json"))
el = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (r, r))
def seg(sh, a, b):
    yy, xx = np.mgrid[0:sh[0], 0:sh[1]].astype(np.float32); v = b - a; n = np.hypot(*v) + 1e-6; v = v / n; t = (xx - a[0]) * v[0] + (yy - a[1]) * v[1]
    return np.hypot(np.maximum(0, np.maximum(-t, t - n)), (xx - a[0]) * v[1] - (yy - a[1]) * v[0])
def load(k):
    a = np.asarray(Image.open(C["files"][k]).convert("RGBA").crop((0, 0, 256, 256))).astype(np.float32).copy(); L = {j: np.float32(LM[k][j]) / 2 for j in ("neck", "pelvis")}
    for s in ("near", "far"): L[s] = {j: np.float32(v) / 2 for j, v in LM[k][s].items()}
    if LM[k]["facing"] == "left":
        a = a[:, ::-1].copy(); m = lambda p: np.float32([255 - p[0], p[1]]); L = {j: m(v) if j in ("neck", "pelvis") else {i: m(p) for i, p in v.items()} for j, v in L.items()}
    if k == "pseudo":  # both claws have holes in the paint
        for x0, x1, y0, y1 in ((33, 57, 133, 157), (208, 231, 144, 159)): q = a[y0:y1, x0:x1]; q[q[..., 3] < 200] = [*np.median(q[q[..., 3] > 200][:, :3], 0), 255]
    al = (a[..., 3] > 60).astype(np.uint8); n, l, st, _ = cv2.connectedComponentsWithStats(al, connectivity=8)
    for i in range(1, n):
        if st[i, 4] < 60 or min(st[i, 2], st[i, 3]) < 5: a[l == i] = 0
    r = C["close"].get(k)
    if r: a[..., :3] = cv2.morphologyEx(a[..., :3], cv2.MORPH_CLOSE, el(r))
    a[..., :3] *= a[..., 3:] / 255; b = cv2.resize(np.pad(a, ((0, 12), (0, 0), (0, 0))), (256 * U, 268 * U), interpolation=cv2.INTER_CUBIC).clip(0, 255)
    na = np.clip((cv2.GaussianBlur(b[..., 3], (0, 0), U * .45) - 70) / 115, 0, 1)[..., None]  # a smooth edge in place of the pixel steps
    sc = lambda v: v * U if not isinstance(v, dict) else {j: p * U for j, p in v.items()}
    return np.dstack([(b[..., :3] / np.maximum(b[..., 3:], 30) * 255).clip(0, 255) * na, na * 255]), {j: sc(v) for j, v in L.items()}
def hsv(p): return cv2.cvtColor((p[..., :3] / np.maximum(p[..., 3:], 1)).clip(0, 1).astype(np.float32), cv2.COLOR_RGB2HSV)
def recolor(b, ra, k):  # paint of the same family moves to the hue and brightness of the knight's present armour; cream, ink and other colours stay
    lo, a0, r0 = (.06, .03, .05) if k in ("bark", "pseudo") else (.16, .08, .1)  # those two are painted very dark
    h, g = hsv(ra), hsv(b); m = (ra[..., 3] > 200) & (h[..., 1] > .38) & (h[..., 2] > .16); n = (b[..., 3] > 200) & (g[..., 1] > .38) & (g[..., 2] > lo)
    pink = (g[..., 0] > 285) & (g[..., 0] < 345) & (g[..., 2] > .62) & (g[..., 1] < .5); lilac = n.sum() < 500 or m.sum() < 500
    g[..., 1] = np.where(pink, g[..., 1] * np.where(g[..., 2] > .86, .15, .7), g[..., 1]); g[..., 0] = np.where(pink & lilac, 265, g[..., 0])
    if lilac: g[..., 1] *= .5
    if not lilac:
        def med(x, y): a = np.deg2rad(x[y]); return math.degrees(math.atan2(np.median(np.sin(a)), np.median(np.cos(a))))
        s, t = med(g[..., 0], n), med(h[..., 0], m); dh = (np.where(pink, s, g[..., 0]) - s + 180) % 360 - 180; w = np.clip((g[..., 1] - .22) / .2, 0, 1) * np.clip((g[..., 2] - a0) / r0, 0, 1) * (np.abs(dh) < 80)
        q = [15, 50, 85]; p = lambda x, y: np.percentile(x[y], q); vs, vt, ss, st = p(g[..., 2], n), p(h[..., 2], m), p(g[..., 1], n), p(h[..., 1], m); up = np.arange(3) * 1e-3
        v = np.interp(g[..., 2], [0, *(vs + up), 1.01], [0, *np.maximum(vt, vs * .72), 1]); u = np.interp(g[..., 1], [0, *(np.minimum(ss, .99) + up), 1.01], [0, *st, 1]); w = cv2.GaussianBlur(w.astype(np.float32), (0, 0), .8)
        g = np.dstack([np.where((w > .02) | pink, t + .35 * (np.clip(dh, -30, 30) if k == "pseudo" else dh), g[..., 0]) % 360, g[..., 1] * (1 - w) + u * w, g[..., 2] * (1 - w) + v * w]).astype(np.float32)
    H, V = g[..., 0], g[..., 2]; q = g[..., 1]  # stray purples of the old paint
    if k in ("stag", "dung", "rhino", "bombardier"): q[(H > 260) | (H < 20)] *= .1
    if k in ("camel", "field", "katydid", "weta", "mole"): q[(H > 260) & (H < 340) & (V < .5)] = 0
    if k == "nasute": x = (q < .38) & (V > .3) & (V < .86); H[x] = 34; q[x] = .45
    return np.dstack([cv2.cvtColor(g.astype(np.float32), cv2.COLOR_HSV2RGB) * b[..., 3:], b[..., 3]])
def area(sh, ps):
    m = np.zeros(sh, np.uint8)
    for p in ps: cv2.fillPoly(m, [np.int32(np.array(p) * U)], 1)
    return m > 0
def arms(k, at):  # shoulder, elbow, hand of the left and right arm as painted, the things they hold, and how far each swings
    l, r, w, q = C["arm"][k]; return [at(l), at(r), [[i, *at(p)] for i, *p in w], q]
def turned(im, ts):  # knights painted face-on turn to the way they walk: face and chest slide forward inside their outline, [centre x, y, half width, height, slide]
    yy, xx = np.mgrid[0:im.shape[0], 0:im.shape[1]].astype(np.float32); d = np.zeros_like(xx)
    for x, y, w, h, s in ts: d += s * U * (1 - ((xx / U - x) / w) ** 2).clip(0) ** 2 * (1 - ((yy / U - y) / h) ** 2).clip(0) ** 2
    assert np.diff(d, axis=1).max(initial=0) < 1  # nothing may fold over
    return cv2.remap(im, xx - d, yy, cv2.INTER_LINEAR) if ts else im
def one(a):
    k, rig = a; im, lm = load(k); im = turned(im, C["turn"].get(k, [])); sh = im.shape[:2]; yy, xx = np.mgrid[0:sh[0], 0:sh[1]].astype(np.float32); rm = np.zeros(sh, bool); legs = [lm["near"], lm["far"]]; hy = min(s["hip"][1] for s in legs); g = lambda n: C[n].get(k, [])
    for s in legs:
        h, n, b, t = (s[j] for j in ("hip", "knee", "ankle", "toe")); rm |= seg(sh, h + (n - h) * .42, n) < 20 * U; rm |= seg(sh, n, b) < 19 * U
        rm |= (np.minimum(seg(sh, b, t), seg(sh, b, b + np.float32([0, 12 * U]))) < 20 * U) & (yy > b[1] - 9 * U)
    kp = area(sh, g("keep")); rm = (rm & ~kp) | area(sh, g("drop")); body = im * (1 - cv2.GaussianBlur(rm.astype(np.float32), (0, 0), 1.2))[..., None]
    edge = cv2.GaussianBlur((cv2.dilate(rm.astype(np.uint8), el(5 * U)) * (yy > hy - 8 * U) * ~kp).astype(np.float32), (0, 0), 1.5)[..., None]; body[..., :3] = body[..., :3] * (1 - edge) + INK * body[..., 3:] / 255 * edge  # inked along the new hem
    for x0, y0, x1, y1, w in g("ink"):
        m = np.zeros(sh, np.uint8); cv2.line(m, (x0 * U, y0 * U), (x1 * U, y1 * U), 255, w * U, cv2.LINE_AA); m = m[..., None] / 255. * (body[..., 3:] < 128); body = body * (1 - m) + np.dstack([INK[None, None] * m, 255 * m])
    n, l, st, _ = cv2.connectedComponentsWithStats((body[..., 3] > 90).astype(np.uint8)); big = st[1:, 4].max(); body = body * cv2.dilate(np.isin(l, [i for i in range(1, n) if st[i, 4] > big * .03]).astype(np.uint8), np.ones((3, 3)))[..., None]
    at = np.asarray(Image.open(io.BytesIO(base64.b64decode(rig["u"].split(",")[1]))).convert("RGBA")).astype(np.float32).copy(); at[..., :3] *= at[..., 3:] / 255
    
    if k == "leafcutter":  # its shield is half the size it fights with
        c0 = np.float32([183, 155]) * U; lf = body * cv2.GaussianBlur(area(sh, [[[183, 82], [199, 108], [201, 140], [190, 168], [180, 168], [168, 140], [168, 108]]]).astype(np.float32), (0, 0), 1)[..., None]
        lf = cv2.warpAffine(lf, np.float64([[1.5, 0, -.5 * c0[0]], [0, 1.5, -.5 * c0[1]]]), sh[::-1], flags=cv2.INTER_CUBIC).clip(0, 255); body = lf + body * (1 - lf[..., 3:] / 255)
    body = recolor(body.astype(np.float32), at, k); br = body[..., :3].max(2, keepdims=True)
    cp = cv2.dilate((~area(sh, g("cape"))).astype(np.uint8), el(2 * U + 1)) == 0
    body[..., :3] = np.where(cp[..., None], np.float32([188, 34, 22]) * np.minimum(1, .72 + .28 * br / 110) * body[..., 3:] / 255, body[..., :3])
    dk = area(sh, g("dark")) & (body[..., 1] > 1.1 * body[..., 0]) & (body[..., 1] > 1.3 * body[..., 2]); body[dk, :3] *= .2; hip = (legs[0]["hip"] + legs[1]["hip"]) / 2; hip[1] -= 1 * U
    r = rig["r"]["head"]; z = C["z"].get(k, 1) * .5 * (math.hypot(*rig["nk"]) * Q / np.hypot(*(lm["neck"] - lm["pelvis"])) + (rig["l1"] + rig["l2"]) * Q / max(np.hypot(*(s["knee"] - s["hip"])) + np.hypot(*(s["ankle"] - s["knee"])) for s in legs))
    o = cv2.warpAffine(cv2.GaussianBlur(body, (0, 0), .3 / z) if z < .8 else body, np.float64([[z, 0, 400 - z * hip[0]], [0, z, 500 - z * hip[1]]]), (800, 800), flags=cv2.INTER_LINEAR).clip(0, 255)
    ys, xs = np.where(o[..., 3] > 8); x0, y0, x1, y1 = xs.min() - 1, ys.min() - 1, xs.max() + 2, ys.max() + 2; o = o[y0:y1, x0:x1]; al = o[..., 3:]
    p = Image.fromarray(np.dstack([np.where(al > 0, o[..., :3] * 255 / np.maximum(al, 1), 0), al]).clip(0, 255).astype(np.uint8), "RGBA"); buf = io.BytesIO(); p.save(buf, "WEBP", quality=88, alpha_quality=92, method=6)
    return k, {"o": [int(x0 - 400), int(y0 - 500)], "nk": round(float((hip[1] - lm["neck"][1]) * z / Q), 1), "a": arms(k, lambda p: [round(float(v)) for q in range(0, len(p), 2) for v in (np.float32(p[q:q + 2]) * U - hip) * z]), "u": "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode()}, p, round(float(z * U / Q), 3)
if __name__ == "__main__":
    F = "versus.html"; html = open(F, encoding="utf8", newline="").read(); i = html.index("const WALK_RIG=") + 15; rigs = json.loads(re.sub(r"([{,])(\w+):(?=[\[{\"\d-])", r'\1"\2":', html[i:html.index("\n", i)].rstrip(";\r")))
    ids = sys.argv[2:] or list(LM); m = re.search(r"const WALK_SIDE=(\{.*?\});", html); D = json.loads(m[1]) if m else {}; pv = []
    with ProcessPoolExecutor(6) as ex:
        for k, d, p, z in ex.map(one, [(k, rigs[k]) for k in ids]): D[k] = d; pv.append((k, p)); print(k, p.size, z, end=" | ")
    line = "const WALK_SIDE=" + json.dumps(D, separators=(",", ":")) + ";"
    html = html[:m.start()] + line + html[m.end():] if m else html.replace("const WALK_STEP=", line + " // the walk's side-on upper bodies, cut by tools/rig/export_side.py: o the top left corner from the hips, nk the neck's height\nconst WALK_STEP=", 1)
    open(F, "w", encoding="utf8", newline="").write(html); print("\nKB", len(line) // 1024)
    if len(sys.argv) > 1:
        W = Image.new("RGB", (7 * 330, -(-len(pv) // 7) * 300), "#ead9b5")
        for n, (k, p) in enumerate(pv): p.thumbnail((326, 296)); W.paste(p, (n % 7 * 330, n // 7 * 300), p)
        W.save(sys.argv[1])
