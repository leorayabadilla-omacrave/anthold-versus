"""Spine-style bone rig for one knight frame: a triangle mesh skinned to bones (body rigid with arms and weapon,
two-bone legs) walked through contact, down, passing and up. The lowest foot is kept on the ground, so the body dips
on each step by itself. Facing: the source frame faces left (forward = -x)."""
import math, numpy as np, cv2
from PIL import Image

def _segd(xx, yy, a, b):
    d = b - a; t = np.clip(((xx - a[0]) * d[0] + (yy - a[1]) * d[1]) / (d @ d), 0, 1)
    return np.hypot(xx - a[0] - t * d[0], yy - a[1] - t * d[1])
def _rot(c, a):
    ca, sa = math.cos(a), math.sin(a); return np.array([[ca, -sa, c[0] - ca * c[0] + sa * c[1]], [sa, ca, c[1] - sa * c[0] - ca * c[1]]])
def _comp(A, B): return (np.vstack([A, [0, 0, 1]]) @ np.vstack([B, [0, 0, 1]]))[:2]
def _app(A, p): return A[:, :2] @ p + A[:, 2]
_g = lambda t, c, w: math.exp(-(((t - c + .5) % 1 - .5) / w) ** 2)
_ang = lambda a, b: math.atan2(b[0] - a[0], b[1] - a[1])  # angle from straight down; +x positive

class Rig:
    def __init__(self, img_rgba, joints, prop_poly, belt_y, swing=26, knee=58):
        self.img = np.array(img_rgba.convert("RGBA")).astype(np.float32)
        H, W = self.img.shape[:2]; self.P = {k: np.array(v, float) for k, v in joints.items()}
        self.swing, self.kneemax = swing, knee
        P = self.P; segs = [("lhip", "lknee"), ("lknee", "lfoot"), ("rhip", "rknee"), ("rknee", "rfoot")]
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        lab = np.argmin(np.stack([_segd(xx, yy, P[a], P[b]) for a, b in segs]), 0) + 1
        prop = np.zeros((H, W), np.uint8)
        if prop_poly: cv2.fillPoly(prop, [np.array(prop_poly, np.int32)], 1)
        lab = np.where((yy > belt_y) & (prop == 0), lab, 0)
        wts = np.stack([cv2.GaussianBlur((lab == i).astype(np.float32), (0, 0), max(4, H / 90)) for i in range(5)])
        wts /= wts.sum(0, keepdims=True) + 1e-6
        S = max(4, H // 100); gx, gy = np.meshgrid(np.arange(0, W + S, S), np.arange(0, H + S, S))
        self.V = np.stack([gx.ravel(), gy.ravel()], 1).astype(np.float64); nx = gx.shape[1]; alpha = self.img[:, :, 3] > 8; tris = []
        for j in range(gx.shape[0] - 1):
            for i in range(nx - 1):
                if alpha[j * S:j * S + S, i * S:i * S + S].any():
                    a, b, c, d = j * nx + i, j * nx + i + 1, (j + 1) * nx + i, (j + 1) * nx + i + 1; tris += [(a, b, c), (b, d, c)]
        self.tris = np.array(tris); vi = np.clip(self.V.astype(int), 0, [W - 1, H - 1])
        self.VW = wts[:, vi[:, 1], vi[:, 0]].T; self.tlab = np.argmax(self.VW[self.tris].mean(1), 1)
        self.ground = max(P["lfoot"][1], P["rfoot"][1])
    def pose(self, t):
        P = self.P; lean = math.radians(1.5 * math.sin(4 * math.pi * t)); body = _rot(P["hip"], lean); A = {"body": body}; feet = []
        for th, sh, hk, kk, fk, ph in (("thF", "shF", "lhip", "lknee", "lfoot", 0), ("thB", "shB", "rhip", "rknee", "rfoot", .5)):
            u = (t + ph) % 1; thigh = math.radians(-self.swing * math.cos(2 * math.pi * u))
            kn = math.radians(6 + 14 * _g(u, .1, .07) + self.kneemax * _g(u, .7, .13))
            rt, rs = _ang(P[hk], P[kk]), _ang(P[kk], P[fk])
            At = _comp(body, _rot(P[hk], -(thigh - rt))); As = _comp(At, _rot(P[kk], -((thigh + kn) - rs - (thigh - rt))))
            A[th], A[sh] = At, As; feet.append(_app(As, P[fk]))
        dy = self.ground - max(f[1] for f in feet)  # plant the lowest foot: this is the step's dip and rise
        for k in A: A[k] = _comp(np.array([[1, 0, 0], [0, 1, dy]]), A[k])
        return A, [f + [0, dy] for f in feet]
    def render(self, t, pad=40):
        A, feet = self.pose(t); parts = ["body", "thF", "shF", "thB", "shB"]
        Vd = sum(self.VW[:, k:k + 1] * (self.V @ A[p][:, :2].T + A[p][:, 2]) for k, p in enumerate(parts)) + pad
        H, W = self.img.shape[:2]; cv = np.zeros((H + 2 * pad, W + 2 * pad, 4), np.float32)
        for L in (3, 4, 0, 1, 2):  # far leg, body, near leg
            for tr in self.tris[self.tlab == L]:
                s, d = self.V[tr].astype(np.float32), Vd[tr].astype(np.float32); x, y, w, h = cv2.boundingRect(d)
                if w <= 0 or h <= 0: continue
                M = cv2.getAffineTransform(s, d - np.float32([x, y]))
                patch = cv2.warpAffine(self.img, M, (w, h), flags=cv2.INTER_LINEAR)
                m = np.zeros((h, w), np.float32); cv2.fillConvexPoly(m, np.round(d - [x, y]).astype(np.int32), 1, lineType=cv2.LINE_AA)
                y1, x1, y2, x2 = max(y, 0), max(x, 0), min(y + h, cv.shape[0]), min(x + w, cv.shape[1])
                pp = patch[y1 - y:y2 - y, x1 - x:x2 - x]; mm = (m[y1 - y:y2 - y, x1 - x:x2 - x] * pp[:, :, 3] / 255)[..., None]
                cv[y1:y2, x1:x2, :3] = cv[y1:y2, x1:x2, :3] * (1 - mm) + pp[:, :, :3] * mm
                cv[y1:y2, x1:x2, 3:] = np.maximum(cv[y1:y2, x1:x2, 3:], mm * 255)
        return Image.fromarray(np.clip(cv, 0, 255).astype(np.uint8), "RGBA"), feet
    def stride(self):  # how far the body travels per full cycle, in source pixels: twice the planted foot's slide over one stance
        _, f0 = self.pose(0.0); _, f1 = self.pose(0.5)
        return 2 * abs(f1[0][0] - f0[0][0])
