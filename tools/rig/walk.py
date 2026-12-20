"""Free walk maker. Cuts one clean leg off a knight (thigh, shin, boot), uses it for both legs, and steps them so the
planted boot moves back at exactly the ground's speed. The body, arms and weapon stay whole and bob once per step.
Knights face right in knights/walk-cut/<species>.png (720 x 720, feet near y 650)."""
import math, numpy as np, cv2

def pre(a):
    a = a.astype(np.float32).copy(); a[..., :3] *= a[..., 3:] / 255; return a
def over(dst, src):
    dst[:] = src + dst * (1 - src[..., 3:] / 255)
def capsule(shape, a, b, ra, rb):  # tapered limb mask, soft by one pixel
    yy, xx = np.mgrid[0:shape[0], 0:shape[1]].astype(np.float32); d = np.subtract(b, a).astype(float)
    t = np.clip(((xx - a[0]) * d[0] + (yy - a[1]) * d[1]) / (d @ d), 0, 1)
    return np.clip(ra + (rb - ra) * t - np.hypot(xx - a[0] - t * d[0], yy - a[1] - t * d[1]) + .5, 0, 1)
def poly(shape, pts):
    m = np.zeros(shape, np.uint8); cv2.fillPoly(m, [np.array(pts, np.int32)], 255, cv2.LINE_AA); return m.astype(np.float32) / 255
def put(img, frm, to, old, new, k=1):  # turn a limb drawn at angle `old` to angle `new`, k times as long, with point frm landing on `to`
    R = lambda a: np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]); M = R(new) @ np.diag([k, 1]) @ R(-old)
    return cv2.warpAffine(img, np.float32(np.column_stack([M, np.array(to, float) - M @ np.array(frm, float)])), (img.shape[1], img.shape[0]), flags=cv2.INTER_LINEAR)
ang = lambda a, b: math.atan2(b[1] - a[1], b[0] - a[0])
ease = lambda x: x * x * (3 - 2 * x)

class Walker:
    """cfg (walks.json): leg [hip, knee, ankle, sole y], r [hip, knee, ankle radius], boot [left, right, top], cut (outline of both
    legs, taken off the body), crotch, keep (weapon or cape in front of the legs), belt [left, right]. Optional: T (a cleaner thigh
    from the other leg), tip (how far the drawn boot is tipped), bar (a pole hidden behind the leg), floor."""
    def __init__(self, img, cfg):
        self.im = np.asarray(img.convert("RGBA")).astype(np.float32); self.c = cfg; sh = self.im.shape[:2]
        hip, knee, ank, sole = cfg["leg"]; r = cfg["r"]; self.hip, self.knee, self.ank = (np.array(v, float) for v in (hip, knee, ank))
        self.th = [np.array(v, float) for v in cfg.get("T", (hip, knee))]
        keep = np.zeros(sh, np.float32)
        for p in cfg.get("keep", []): keep = np.maximum(keep, poly(sh, p))
        legs = np.zeros(sh, np.float32)
        for p in cfg["cut"]: legs = np.maximum(legs, poly(sh, p))
        x0, x1, top = cfg["boot"]; tip = cfg.get("tip", 0); up = np.arange(sh[0])[:, None] < max(cfg["belt"][0][1], cfg["belt"][1][1]) + 4; free = (1 - keep) * np.maximum(cv2.dilate(legs, np.ones((3, 3))), up)
        bp = [[x0, top], [(x0 + ank[0]) / 2, top - 2], [ank[0] + r[2] * 1.25, top - 2 + tip * 10], [x1, top + (sole - top) * (.25 if not tip else -.1)], [x1, sole + 3], [x0, sole + 3]]
        boot = poly(sh, bp) * (1 - keep)
        part = lambda m: pre(np.dstack([self.im[..., :3], self.im[..., 3] * m]))
        n, lab, st, _ = cv2.connectedComponentsWithStats((boot * self.im[..., 3] > 40).astype(np.uint8)); boot[lab != 1 + int(np.argmax(st[1:, 4]))] = 0
        self.boot = part(boot)
        def limb(m):  # where a weapon hid the limb, fill in with the limb's own dark colour
            o = part(m * free); seen = self.im[..., :3][(m * free > .9) & (self.im[..., 3] > 200)]; hid = m * cv2.GaussianBlur(keep, (0, 0), 1.2)
            if len(seen) and hid.max() > .3: u = pre(np.dstack([np.full((*sh, 3), np.percentile(seen, 38, axis=0), np.float32), 255 * np.minimum(1, hid * 1.6)])); over(u, o); o = u
            return o
        self.thigh = limb(capsule(sh, *self.th, r[0], r[1])); self.shin = limb(capsule(sh, knee, np.add(ank, np.subtract(ank, knee) * .12), r[1], r[2]))
        bl, br = cfg["belt"]; w = .3 * (br[0] - bl[0]); cr = cfg["crotch"]  # the hips keep a wedge down to the crotch
        wedge = poly(sh, [[cr[0] - w, min(bl[1], br[1])], [cr[0] + w, min(bl[1], br[1])], [cr[0] + w * .25, cr[1]], [cr[0] - w * .25, cr[1]]])
        m = 1 - legs * (1 - np.maximum(keep, wedge)); m[int(cfg.get("floor", 641)):] = 0; 
        solid = ((m * self.im[..., 3]) > 60).astype(np.uint8); near = cv2.dilate(legs, np.ones((19, 19))) * (1 - keep) > .5
        thin = cv2.dilate(cv2.morphologyEx(solid, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8)), np.ones((3, 3))) == 0; m[near & thin] = 0  # slivers left along the cut
        n, lab, st, _ = cv2.connectedComponentsWithStats(((m * self.im[..., 3]) > 10).astype(np.uint8))
        for i in range(1, n):
            if st[i, 4] < 450: m[lab == i] = 0
        self.body = part(m)
        if "bar" in cfg:
            a, b, t = cfg["bar"]; u = np.zeros((*sh, 4), np.uint8); cv2.line(u, tuple(map(int, a)), tuple(map(int, b)), (22, 17, 22, 255), int(t / 1.45), cv2.LINE_AA)
            u = u.astype(np.float32); over(u, self.body); self.body = u
        self.l1, self.l2 = np.linalg.norm(self.knee - self.hip), np.linalg.norm(self.ank - self.knee); self.l1 = max(self.l1, min(.85 * self.l2, 1.4 * self.l1))
        self.L = self.l1 + self.l2; self.k1 = max(1, self.l1 / np.linalg.norm(self.th[1] - self.th[0]))  # a thigh drawn short is stretched to reach the hip
        self.stride = cfg.get("stride", .8) * self.L; self.lift = cfg.get("lift", .2) * self.L; self.ah = sole - ank[1]
        cx = (bl[0] + br[0]) / 2; wd = br[0] - bl[0]; cfg.setdefault("hips", [cx - .1 * wd, cx + .12 * wd]); cfg.setdefault("hipy", hip[1] + 5)
    def foot(self, u):  # ankle relative to the hip's ground line, and the boot's tilt (toe up is negative)
        S = self.stride; st = .6  # share of the cycle a boot stays planted
        if u < st:
            k = u / st; x = S * (.5 - k); tilt = -.30 * max(0, 1 - k / .16) + .62 * ease(max(0, (k - .72) / .28))
            y = .13 * self.L * ease(max(0, (k - .72) / .28))
        else:
            k = (u - st) / (1 - st); x = S * (-.5 + ease(k) * 1.0); y = .13 * self.L * (1 - k) ** 2 + self.lift * math.sin(math.pi * min(1, k * 1.02)) * (1 - .35 * k)
            tilt = .62 * (1 - ease(min(1, k / .55))) - .30 * ease(max(0, (k - .5) / .5))
        return x, max(0, y), tilt
    def frame(self, t):
        H, W = self.im.shape[:2]; ground = 650.; c = self.c; cv = np.zeros((H, W, 4), np.float32)
        bob = .022 * self.L * math.cos(4 * math.pi * (t - .05))  # lowest just after each boot lands
        hipy = ground - self.ah - c.get("tall", .9) * self.L + bob; dy = hipy - c["hipy"]; cx = sum(c["hips"]) / 2
        tilt = math.radians(c.get("sway", 1.2)) * math.sin(4 * math.pi * t + .6)
        for far in (1, 0):
            u = (t + .5 * far) % 1; fx, fy, bt = self.foot(u); h = np.array([c["hips"][far], hipy])
            a = np.array([cx + fx + (c["hips"][far] - cx) * .6, ground - self.ah - fy])
            d = a - h; D = min(np.linalg.norm(d), self.L * .998); d = d / np.linalg.norm(d) * D; a = h + d
            q = math.acos(np.clip((self.l1 ** 2 + D * D - self.l2 ** 2) / (2 * self.l1 * D), -1, 1)); base = math.atan2(d[1], d[0])
            k = h + self.l1 * np.array([math.cos(base - q), math.sin(base - q)])  # the knee always bends forward (right)
            lg = np.zeros((H, W, 4), np.float32)
            over(lg, put(self.shin, self.knee, k, ang(self.knee, self.ank), ang(k, a))); over(lg, put(self.boot, self.ank, a, c.get("tip", 0), bt)); over(lg, put(self.thigh, self.th[1], k, ang(*self.th), ang(h, k), self.k1))
            if far: lg[..., :3] *= .62
            over(cv, lg)
        over(cv, put(self.body, (cx, c["hipy"]), (cx, hipy), 0, tilt))
        a = cv[..., 3:]; out = cv.copy(); out[..., :3] = np.where(a > 0, cv[..., :3] * 255 / np.maximum(a, 1e-3), 0)
        return out.clip(0, 255).astype(np.uint8)
