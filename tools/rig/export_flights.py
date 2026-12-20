"""Cuts each flyer's wings off one clean flight picture (knights/fly-cut) and packs body and wings into versus.html as FLY_RIG, at the size
of its old flight frames. The game flaps the wings live. Run from the repo root: python tools/rig/export_flights.py"""
import re, json, base64, io, math, numpy as np, cv2
from PIL import Image
F = "versus.html"; R = 2.0
html = open(F, encoding="utf8", newline="").read(); J = json.load(open("tools/rig/flights.json")); line = html[html.index("const FLY_PNG="):]; line = line[:line.index("\n")]
def clean(a):  # drop dust and scraps of the neighbouring poses
    n, lab, st, _ = cv2.connectedComponentsWithStats((a[..., 3] > 24).astype(np.uint8)); big = 1 + int(np.argmax(st[1:, 4]))
    for i in range(1, n):
        x, y, w, h, s = st[i]
        if i != big and (s < 40 or min(x, y) < 2 or x + w > a.shape[1] - 2 or y + h > a.shape[0] - 2): a[lab == i] = 0
    a[..., 3] = np.where(a[..., 3] < 16, 0, a[..., 3]); return a
def one(k, wings):
    im = clean(np.asarray(Image.open(f"knights/fly-cut/{k}.png").convert("RGBA")).copy()).astype(np.float32); H, W = im.shape[:2]
    old = np.asarray(Image.open(io.BytesIO(base64.b64decode(re.search(k + r':"data:image/\w+;base64,([^"]+)"', line)[1]))).convert("RGBA").crop((0, 112, 1152, 224)))[..., 3]
    hs = [np.ptp(np.where((old[:, i * 144:i * 144 + 144] > 60).any(1))[0]) + 1 for i in (0, 4)]
    s = max(hs) / (np.ptp(np.where((im[..., 3] > 60).any(1))[0]) + 1); z = s * R
    left = np.ones((H, W), np.float32); layers = []
    for w in wings:
        m = np.zeros((H * 4, W * 4), np.uint8); cv2.fillPoly(m, [np.int32(np.round(np.array(r) * 4)) for r in w["cut"]], 255)
        m = np.minimum(left, cv2.resize(m, (W, H), interpolation=cv2.INTER_AREA) / 255.); left = left - m; layers.append(m)
    K = np.ones((3, 3), np.uint8); solid = cv2.morphologyEx((left * im[..., 3] > 60).astype(np.uint8), cv2.MORPH_OPEN, np.ones((6, 6), np.uint8)); thin = cv2.dilate(solid, K) == 0
    for i, m in enumerate(layers):  # a thin strip along the cut is the wing's own outline: it moves with the wing
        strip = (thin & (cv2.dilate((m > .5).astype(np.uint8), np.ones((11, 11), np.uint8)) > 0)) * left; layers[i] = m + strip; left = left - strip
    b = left * im[..., 3] > 60; n, lab, st, _ = cv2.connectedComponentsWithStats(b.astype(np.uint8))
    for i in range(1, n):  # slivers of wing edge left round the body
        if st[i, 4] < 60: left[cv2.dilate((lab == i).astype(np.uint8), np.ones((3, 3))) > 0] = 0
    ys, xs = np.where(left * im[..., 3] > 60); cx, cy = xs.mean(), ys.mean(); hull = cv2.convexHull(np.column_stack([xs, ys]).astype(np.int32))[:, 0] - [cx, cy]
    feet = []
    for t in np.linspace(-.7, .5, 7):  # the lowest points of the body as it leans
        p = hull[np.argmax(hull[:, 0] * math.sin(t) + hull[:, 1] * math.cos(t))]; q = [round(float(v) * z, 1) for v in p]; feet += [q] if q not in feet else []
    P = lambda p: [round((p[0] - cx) * z, 2), round((p[1] - cy) * z, 2)]; ims = []; rs = []; x = 0
    for m in [left] + layers:
        a = im.copy(); a[..., 3] *= m; a[..., :3] *= a[..., 3:] / 255
        o = cv2.resize(a, (round(W * z), round(H * z)), interpolation=cv2.INTER_AREA if z < 1 else cv2.INTER_CUBIC).clip(0, 255); al = o[..., 3:]; o[..., :3] = np.where(al > 0, o[..., :3] * 255 / np.maximum(al, 1), 0)
        o = Image.fromarray(o.clip(0, 255).astype(np.uint8), "RGBA"); bb = o.getchannel("A").point(lambda v: 255 * (v > 8)).getbbox(); ims.append(o.crop(bb)); rs.append([x, 0, bb[2] - bb[0], bb[3] - bb[1], round(bb[0] - cx * z, 2), round(bb[1] - cy * z, 2)]); x += bb[2] - bb[0] + 2
    at = Image.new("RGBA", (x, max(i.height for i in ims)))
    for i, r in zip(ims, rs): at.paste(i, (r[0], 0))
    buf = io.BytesIO(); at.save(buf, "WEBP", quality=90, alpha_quality=95, method=6); wg = []
    for w, m in zip(wings, layers):
        yy, xx = np.where(m * im[..., 3] > 60); wg.append([*P(w["at"]), round(math.radians(w["swing"]), 3), w["squash"], round(math.atan2(yy.mean() - w["at"][1], xx.mean() - w["at"][0]), 3)])  # pivot, swing, squash, the wing's own direction
    return dict(r=rs, w=wg, f=feet, u="data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode()), s, len(buf.getvalue())
res = {}; tot = 0
for k, w in J.items(): res[k], s, n = one(k, w); tot += n; print(k, "scale %.2f" % s, n)
rig = "const FLY_RIG={" + ",".join(k + ":" + re.sub(r'"(\w+)":', r"\1:", json.dumps(d, separators=(",", ":"))) for k, d in res.items()) + "};\n"
html = re.sub(r"^const FLY_RIG=\{.*\};\r?\n", "", html, flags=re.M); i = html.index("const FLY_PNG="); open(F, "w", encoding="utf8", newline="").write(html[:i] + rig + html[i:]); print("total KB", tot // 1024)
