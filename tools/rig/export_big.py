"""Cuts knights out of the big colour sheets (knights/cutouts, from knights/final) and the species pictures (knights/imported-art) into jointed parts and packs them into versus.html's WALK_RIG.
big.json holds the outlines, in cut-out pixels after mirroring (every knight faces right). Run from the repo root, after export_walks.py:
python tools/rig/export_big.py [preview.png [knights to redo]]"""
import sys, re, json, base64, io, math, numpy as np, cv2
from PIL import Image
from concurrent.futures import ProcessPoolExecutor
F = "versus.html"; Q = 2; S = 800, 688  # Q: part pixels per rig unit; S: size of the picture being cut
J = json.load(open("tools/rig/big.json")); INK = np.float32([24, 20, 17]); CREAM = np.float32([243, 233, 207])
el = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (r, r))
def poly(p):
    m = np.zeros((S[1], S[0]), np.uint8)
    for q in ([] if not p else p if isinstance(p[0][0], list) else [p]): cv2.fillPoly(m, [np.int32(np.round(np.array(q) * 8))], 255, cv2.LINE_AA, 3)
    return m.astype(np.float32)[..., None] / 255
def over(dst, src): return src + dst * (1 - src[..., 3:] / 255)
def flat(m, col): return np.dstack([np.broadcast_to(np.float32(col), (*m.shape[:2], 3)) * m, 255 * m]).astype(np.float32)
def load(sheet):  # premultiplied; cream trim that the cut-out tool took for paper is put back
    a = np.asarray(Image.open(f"knights/cutouts/{sheet}.png").convert("RGBA"))[:, ::-1].astype(np.float32).copy(); s = (a[..., 3] > 110).astype(np.uint8)
    hole = (cv2.morphologyEx(np.pad(s, 12), cv2.MORPH_CLOSE, el(9))[12:-12, 12:-12] > 0) & (a[..., 3] < 230)
    n, lab, st, _ = cv2.connectedComponentsWithStats(1 - s); hole |= np.isin(lab, [i for i in range(1, n) if st[i, 4] < 1200])
    al = a[..., 3:] / 255; return np.where(hole[..., None], np.dstack([a[..., :3] * al + CREAM * (1 - al), np.full(al.shape, 255, np.float32)]), np.dstack([a[..., :3] * al, al * 255]))
def paper(f, mirror, keep):  # a species picture on plain paper: clear outside the ink and in the wide gaps between limbs; narrow cream trim stays
    a = np.asarray(Image.open(f"knights/imported-art/{f}.jpg").convert("RGB")).astype(np.float32)
    if mirror: a = a[:, ::-1].copy()
    h, w = a.shape[:2]; yy, xx = np.mgrid[0:h, 0:w] / 1024.; b = np.ones((h, w), bool); b[25:-25, 25:-25] = False; B = np.zeros_like(a); X = np.dstack([np.ones_like(xx), xx, yy, xx * yy, xx**2, yy**2]); ok = np.abs(a - np.median(a[b], 0)).max(2) < 22
    for c in range(3): B[..., c] = X @ np.linalg.lstsq(X[ok][::37], a[..., c][ok][::37], rcond=None)[0]
    bg = (np.abs(cv2.GaussianBlur(a, (0, 0), .7) - B).max(2) < 20).astype(np.uint8); n, l, st, _ = cv2.connectedComponentsWithStats(bg, connectivity=4); wide = cv2.distanceTransform(bg, cv2.DIST_L2, 3)
    out = np.isin(l, list(set(np.unique(np.concatenate([l[0], l[-1], l[:, 0], l[:, -1]]))) - {0}))
    for i in np.unique(l[(wide > 13) & (keep < .5)]): out |= l == i
    out &= bg > 0; soft = cv2.dilate(out.astype(np.uint8), np.ones((5, 5))) > 0; al = np.where(out, 0, np.where(soft, np.clip((np.abs(a - B).max(2) - 10) / 110, 0, 1), 1))[..., None]
    o = np.dstack([np.where(al > .02, a - (1 - al) * B, 0).clip(0, 255), al * 255]).astype(np.float32); s = (al[..., 0] > .43).astype(np.uint8)
    m = (cv2.morphologyEx(np.pad(s, 12), cv2.MORPH_CLOSE, el(9))[12:-12, 12:-12] > 0) & (al[..., 0] < .9) & (wide < 5); return np.where(m[..., None], np.dstack([a, np.full((h, w), 255, np.float32)]), o)
SH = {}
def lift(a, gain, lo=.3, span=.25):  # the coloured armour a step brighter than on paper (ink and cream untouched), so knights read apart at battle size
    c = a[..., :3]; mx = c.max(2, keepdims=True); sat = (mx - c.min(2, keepdims=True)) / np.maximum(mx, 1); w = np.clip((sat - lo) / span, 0, 1) * np.clip((mx - 28) / 30, 0, 1)
    k = 1 + w * (np.minimum(gain, 225 / np.maximum(mx, 1)).clip(1) - 1); m = mx * k; o = a.copy(); o[..., :3] = (m - (m - c * k) * (1 + .12 * w)).clip(0, 255); return o
GAIN = {"beetles": 1.75, "butterflies": 1.35, "bees": 1.12, "crickets": 1.2, "termites": 1.3, "flies": 1.45}
def src(sheet):  # sets the picture size that poly() draws at
    global S; fly = (.04, .05) if sheet in ("flies", "fruitfly", "horsefly", "botfly", "robberfly") else (); c = J.get(sheet, {});  # the flies' violet is so grey that it needs a lower gate
    S = (1024, 1024) if "art" in c else (800, 688)
    if sheet not in SH: SH[sheet] = lift(paper(c["art"], c["mirror"], sum(poly([p])[..., 0] for p in c["head"] + c.get("keep", []))), c.get("gain", 1.3), *fly) if "art" in c else lift(load(sheet), GAIN.get(sheet, 1.35), *fly)
    return SH[sheet]
def solid(p, small=140):  # the piece itself, without crumbs left beside a cut
    n, lab, st, _ = cv2.connectedComponentsWithStats((p[..., 3] > 80).astype(np.uint8))
    if n < 2: return p
    big = st[1:, 4].max(); keep = np.isin(lab, [i for i in range(1, n) if st[i, 4] > max(small, big * .02)]).astype(np.uint8); return p * cv2.dilate(keep, np.ones((3, 3), np.uint8))[..., None]
def filled(g):  # the whole outline of a wing, its clear panes included
    m = cv2.morphologyEx((g[..., 3] > 100).astype(np.uint8), cv2.MORPH_CLOSE, el(25)); o = np.zeros_like(m); cv2.drawContours(o, cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], -1, 1, -1); return o.astype(np.float32)[..., None]
def one(k):
    c = J[k]; me = k if "art" in c else c["sheet"]; im = src(me).copy(); z = c["z"]; H = np.float64(c["H"]); parts = []; P = lambda n: poly(c.get(n))
    for p, col in c.get("paint", []): im = over(im, flat(poly(p), col))
    for p, col in c.get("back", []): m = poly(p) * ((im[..., 3:] < 200) | (im[..., :3].min(2, keepdims=True) > 120)); im = over(im, flat(m, col))
    im = im * (1 - P("drop")); til = math.radians(c.get("tilt", 0)); R = np.float64([[math.cos(til), -math.sin(til)], [math.sin(til), math.cos(til)]]); up = lambda p: R @ (np.float64(p) - H) + H
    def add(name, img, piv, rot=0, scale=1, flip=False, dark=False):  # crop, turned by rot and scaled about its pivot
        s = scale * z * Q; M = (np.float64([[-1 if flip else 1, 0], [0, 1]])); A = np.float64([[math.cos(rot), -math.sin(rot)], [math.sin(rot), math.cos(rot)]]) @ M * s; N = 1400
        o = cv2.warpAffine(cv2.GaussianBlur(img, (0, 0), .28 / s) if s < .8 else img, np.column_stack([A, np.float64([N / 2, N / 2]) - A @ np.float64(piv)]), (N, N), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC).clip(0, 255)
        if dark: o[..., :3] *= .6
        yy, xx = np.where(o[..., 3] > 8); x0, y0, x1, y1 = xx.min() - 1, yy.min() - 1, xx.max() + 2, yy.max() + 2; o = o[y0:y1, x0:x1]; al = o[..., 3:]
        parts.append((name, Image.fromarray(np.dstack([np.where(al > 0, o[..., :3] * 255 / np.maximum(al, 1), 0), al]).clip(0, 255).astype(np.uint8), "RGBA"), x0 - N / 2, y0 - N / 2))
    # upper body
    body = im.copy(); front = [P("fore"), P("wpn"), P("arm"), P("off"), P("tail"), P("cape"), P("legs")] + [poly(w["cut"]) * (1 - P("hold")) for w in c.get("wings", []) if "from" not in w and "sheet" not in w]
    if "heal" in c: body = over(body, flat(P("heal") * np.maximum(np.maximum(P("fore"), P("arm")), P("off")), INK))
    for p, col in c.get("over", []): body = over(body, flat(poly(p), col))
    for m in front[:6] * ("heal" not in c) + front[6:] + [P("bx")]: body = body * (1 - m)
    if "heal" in c:
        for m in front[:6]: body = body * (1 - m * (1 - P("heal")))
    head = im * P("head") * (1 - P("fore")); body = body * (1 - P("head") * (np.arange(S[1])[:, None, None] < c["neck"][1] - 14))
    if "mir" in c:  # a side hidden behind the weapon, copied from the other side
        m = im * poly(c["mir"][0]); ax = c["mir"][1]; fl = cv2.warpAffine(m, np.float64([[-1, 0, 2 * ax], [0, 1, 0]]), S); body = over(fl, body)
    for p, col in c.get("under", []): body = over(flat(poly(p), col), body)
    for x, y, r, col in c.get("discs", []): d = np.zeros((S[1], S[0]), np.uint8); cv2.circle(d, (int(x * 8), int(y * 8)), int(r * 8), 255, -1, cv2.LINE_AA, 3); body = over(body, flat(d[..., None] / 255., col))
    if "art" in c: body = body * cv2.dilate(cv2.morphologyEx((body[..., 3] > 80).astype(np.uint8), cv2.MORPH_OPEN, el(15)), el(7))[..., None]  # no slivers of wing or scarf
    add("body", solid(body, 900 if "art" in c else 400), H, til); add("head", solid(head, 60), c["neck"], til)
    sh, eb, wr = c["sh"], c["el"], c.get("wr")
    bone = np.zeros((S[1], S[0]), np.uint8); cv2.line(bone, tuple(map(int, sh)), tuple(map(int, eb)), 255, c.get("thick", 30), cv2.LINE_AA)
    add("arm", over(flat(bone[..., None] / 255., INK), im * P("arm")), sh, til); fore = im * P("fore")
    for x0, y0, x1, y1, w in c.get("ink", []): t = np.zeros((S[1], S[0]), np.uint8); cv2.line(t, (x0, y0), (x1, y1), 255, w, cv2.LINE_AA); fore = over(flat(t[..., None] / 255., INK), fore)
    add("fore", solid(fore), eb, til)
    if wr: add("wpn", solid(im * P("wpn")), wr, til)
    if "off" in c: add("off", solid(im * P("off") * (1 - P("head"))), c["op"], til)
    for n in ("tail", "cape"):
        if n in c: add(n, solid(im * P(n) * (1 - P("fore"))), c[n + "p"], til, 1, n == "cape")
    wings = []
    for i, w in enumerate(c.get("wings", [])):
        q = c["wings"][w["from"]] if "from" in w else w; g = (src(w["sheet"]) if "sheet" in w else im) * poly(q["cut"])
        if "fillc" in q: g = over(flat(filled(g), q["fillc"]), g)
        if "fill" in q:  # the arm was drawn over this wing: paint the wing on underneath it
            m = (cv2.dilate(((sum(P(n) for n in (["fore", "arm"] if "sheet" in c else ["fore", "arm", "off", "wpn"])) if "over" not in q else poly(q["over"]))[..., 0] > 0).astype(np.uint8), np.ones((7, 7))) & (poly(q["cut"])[..., 0] > .5)).astype(np.uint8); b = np.broadcast_to(np.float32(q["fill"]), (*m.shape, 3))
            g = np.where(m[..., None] > 0, np.dstack([b, np.full(m.shape, 255, np.float32)]), g); a0 = np.float64(q["at"]); v = np.mean(np.argwhere(m > 0)[:, ::-1], 0) - a0; ve = np.zeros_like(m)
            for t in (-.35, 0, .35): e = a0 + 3 * (np.float64([[math.cos(t), -math.sin(t)], [math.sin(t), math.cos(t)]]) @ v); cv2.line(ve, tuple(map(int, a0)), tuple(map(int, e)), 255, 3, cv2.LINE_AA)
            g = over(g, flat(ve[..., None] / 255. * m[..., None], INK))  # veins run on over the patch
        fl = "from" in w or w.get("flip", False); src(me); add(f"wing{i}", solid(g, 60), q.get("pa", q["at"]), til, w.get("k", 1), fl); v = (up(w["at"]) - H) * z; wings.append([*v.round(2).tolist(), *w["beat"], round(math.atan2(*reversed((up(np.mean(np.array(q["cut"]), 0)) - up(q.get("pa", q["at"]))) * ([-1, 1] if fl else [1, 1]))), 2)])
    # one leg, used for both: each piece is turned to hang straight down from its joint
    lg = c["leg"]; lk = c.get("legk", 1); L = []
    for n in ("thigh", "shin"):
        g = lg[n]; a, b = np.float64(g["a"]), np.float64(g["b"]); d = (b - a) * ([-1, 1] if g.get("flip") else [1, 1]); piece = im * poly(g["cut"])
        if n == "thigh": u = np.zeros((S[1], S[0]), np.uint8); cv2.line(u, tuple(map(int, a)), tuple(map(int, (a + b) / 2)), 255, g.get("thick", 46), cv2.LINE_AA); piece = over(flat(u[..., None] / 255., INK), piece)
        if n == "thigh":  # rounded at the hip, so it turns under the skirt without a corner showing
            yy, xx = np.mgrid[0:S[1], 0:S[0]].astype(np.float32); v = (b - a) / np.hypot(*(b - a)); lo = (xx - a[0]) * v[0] + (yy - a[1]) * v[1]; la = np.abs((yy - a[1]) * v[0] - (xx - a[0]) * v[1]); hw = g.get("thick", 46) / 2
            piece = piece * np.clip(np.where(lo < 0, hw - np.hypot(lo, la), hw + lo * .35 - la) + .5, 0, 1)[..., None]
        piece = solid(piece); k1 = g.get("k", 1); L.append(math.hypot(*d) * z * lk * k1)
        for dk in (False, True): add(n + ("2" if dk else ""), piece, a, math.pi / 2 - math.atan2(d[1], d[0]), lk, g.get("flip", False), dk)
    b = lg["boot"]; bi = src(b.get("sheet", me)); bi = bi * poly(b["cut"])
    if b.get("sheet") == "ants" and me != "ants": red = (bi[..., 0] > 60) & (bi[..., 0] > 1.8 * bi[..., 1]) & (bi[..., 0] > 1.8 * bi[..., 2]); bi[red, :3] = INK * bi[red, 3:] / 255  # no ant red on other colonies
    for dk in (False, True): add("boot2" if dk else "boot", solid(bi), b["a"], 0, lk * b.get("k", 1), b.get("flip", False), dk)
    src(me); ah = (b["sole"] - b["a"][1]) * z * lk * b.get("k", 1)
    ORDER = ["body", "head", "arm", "fore", "wpn", "off", "tail", "cape", "wing0", "wing1", "thigh", "shin", "boot", "thigh2", "shin2", "boot2"]
    x = y = row = W = 0; pos = {}
    for n, p, ox, oy in sorted(parts, key=lambda p: -p[1].height):
        if x + p.width > 620 and x: x = 0; y += row + 2; row = 0
        pos[n] = (x, y); x += p.width + 2; row = max(row, p.height); W = max(W, x)
    at = Image.new("RGBA", (W, y + row)); r = {}
    for n, p, ox, oy in parts: at.paste(p, pos[n]); r[n] = [*pos[n], p.width, p.height, round(float(ox), 1), round(float(oy), 1)]
    buf = io.BytesIO(); at.save(buf, "WEBP", quality=90, alpha_quality=95, method=6); rel = lambda p, o: ((up(p) - up(o)) * z).round(2).tolist()
    tip = np.where(poly(c["wpn" if wr else "fore"])[..., 0] * im[..., 3] > 90); far = up([tip[1][np.argmax(np.hypot(tip[1] - sh[0], tip[0] - sh[1]))], tip[0][np.argmax(np.hypot(tip[1] - sh[0], tip[0] - sh[1]))]])
    if "tip" in c: far = up(c["tip"])
    d = dict(big=Q, r=r, nk=rel(c["neck"], H), sh=rel(sh, H), el=rel(eb, sh), l1=round(L[0], 2), l2=round(L[1], 2), ah=round(float(ah), 2), st=round(c.get("stride", .92) * sum(L), 2), li=round(.2 * sum(L), 2),
             hip=[round(-c["hw"] * z, 2), round(c["hw"] * z, 2)], fr=round(c["fr"] * z, 2), tp=rel(R.T @ (far - H) + H, wr or eb), m=c["m"], w=wings, hang=c.get("hang", .95), kind=c.get("kind", "swing"))
    if wr: d["wr"] = rel(wr, eb)
    if "off" in c: d["op"] = rel(c["op"], H); d["of"] = c.get("offfront", 0)
    if "grip" in c: d["gp"] = rel(c["grip"], eb)
    for n in ("tail", "cape"):
        if n in c: d[n] = rel(c[n + "at"] if n + "at" in c else c[n + "p"], H)
    d["u"] = "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode(); return d, at, len(buf.getvalue())
if __name__ == "__main__":
    html = open(F, encoding="utf8", newline="").read(); i = html.index("const WALK_RIG={"); e = html.index("\n", i); line = html[i:e]; ats = []; tot = 0; ids = sys.argv[2:] or list(J); steps = {}
    with ProcessPoolExecutor(8) as ex: R = dict(zip(ids, ex.map(one, ids)))
    for k in ids:
        d, at, n = R[k]; tot += n; ats.append(at); steps[k] = round(d["st"] * 121.53 / int(re.search(r"[{,]" + k + r":\{y:\d+,h:(\d+)", html)[1]), 1); body = re.sub(r'"(\w+)":', r"\1:", json.dumps(d, separators=(",", ":"))).replace("\\", "")
        m = re.search(r"(?<=[{,])" + k + r":\{", line); j = line.index('"}', m.start()) + 2; line = line[:m.start()] + k + ":" + body + line[j:]; print(k, at.size, n)
    html = html[:i] + line + html[e:]; a = html.index("const WALK_STEP={"); b = html.index("}", a); s = json.loads(html[a + 16:b + 1]); s.update(steps); html = html[:a + 16] + json.dumps(s, separators=(",", ":")) + html[b + 1:]
    open(F, "w", encoding="utf8", newline="").write(html); print("total KB", tot // 1024)
    if len(sys.argv) > 1:
        for p in range(0, len(ats), 8):
            W = Image.new("RGB", (4 * 640, 2 * 700), "#d8b98a")
            for n, a in enumerate(ats[p:p + 8]): W.paste(a, (n % 4 * 640, n // 4 * 700), a)
            W.save(sys.argv[1].replace(".png", f"{p // 8}.png"))
