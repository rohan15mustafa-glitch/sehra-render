"""Sheet wali kahani ka engine. shots.py = shot list. python anim.py test <i> <n> all|"sec sec"  |  python anim.py <k> <n>"""
import bisect, json, os, re, subprocess, sys
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import horror_fx as X
from cut import SHEET

cv2.setNumThreads(1)
FPS, W, H, BAR = 24, 1920, 816, 132
D = json.load(open("data.json", encoding="utf-8"))
N = int(D["dur"] * FPS)
LIP, CUE = D["lip"], D["cue"]
LN = {q["id"]: q for q in D["lines"]}
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)


ENG = next((q for q in ("engine", "../engine") if os.path.isdir(q)), None)
sys.path.insert(0, ENG)
import eyes as EY, manzar as MZ, thehrao as TH, chehra as CH, jazba as JZ, lipsync as LS, jor as JR

def ss(a, b, x):
    q = np.clip((x - a) / (b - a), 0, 1)
    return q * q * (3 - 2 * q)


lerp = lambda a, b, p: a + (b - a) * p
FONT = os.environ.get("CAPFONT", "C:/Windows/Fonts/segoeuib.ttf")
_I = {}


def up(k, w=None):
    key = (k, w)
    if key not in _I:
        m = cv2.imread(f"up/{k.replace('homeday', 'home').replace('homelit', 'home')}.jpg")
        if k in ("homeday", "homelit"):                        # wahi kamra: din / batti jali hui
            f = m.astype(np.float32)
            if k == "homeday":
                b = cv2.GaussianBlur(np.clip((f[..., 0] - f[..., 2] * 1.25 - 26) / 40, 0, 1), (0, 0), 2)[..., None]
                f = 255 * (f / 255) ** .56 * np.float32((.88, 1.0, 1.08))
                f = f * (1 - b) + np.float32((205, 232, 240)) * b
            else:
                f = 255 * (f / 255) ** .68 * np.float32((.82, 1.04, 1.22))
            m = f.clip(0, 255).astype(np.uint8)
        if w:
            m = cv2.resize(m, (w, int(m.shape[0] * w / m.shape[1])), interpolation=cv2.INTER_AREA)
        _I[key] = m
    return _I[key]


def soft(poly, shape, s, k=8.):
    """naram kinare wala mask. s = dhundlapan px (poori tasveer ke px)"""
    h, w = int(shape[0] / k), int(shape[1] / k)
    m = np.zeros((h, w), np.uint8)
    cv2.fillPoly(m, [np.int32(np.float32(poly) / k)], 255)
    m = cv2.GaussianBlur(m, (0, 0), max(.6, s / k))
    return cv2.resize(m, (shape[1], shape[0]), interpolation=cv2.INTER_LINEAR).astype(np.float32) / 255


# ------------------------------------------------ gehrai wala camera
def shoot(im, cx, cy, w, depth=None, par=(0, 0), zoomp=0., extra=None, interp=cv2.INTER_LINEAR):
    """cx,cy = dekhne ki jagah (tasveer px), w = kitni chaurai. depth 0 = door, 1 = qareeb; par = qareeb wali cheez kitne screen px sarke"""
    s = w / W
    mx, my = cx + (xx - W / 2) * s, cy + (yy - H / 2) * s
    if depth is not None:
        dh, dw = depth.shape
        kx, ky = dw / im.shape[1], dh / im.shape[0]
        qx, qy = mx, my
        for _ in range(2):
            d = cv2.remap(depth, (qx * kx).astype(np.float32), (qy * ky).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            z = 1 / (1 + zoomp * d)
            qx = cx + (xx - W / 2) * s * z - par[0] * s * d
            qy = cy + (yy - H / 2) * s * z - par[1] * s * d
        mx, my = qx, qy
    if extra:
        mx, my = extra(mx, my)
    if s > 1.6:
        key = (id(im), "half")
        if key not in _I:
            _I[key] = cv2.resize(im, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)
        return cv2.remap(_I[key], (mx * .5 - .25).astype(np.float32), (my * .5 - .25).astype(np.float32), interp, borderMode=cv2.BORDER_REFLECT).astype(np.float32)
    return cv2.remap(im, mx.astype(np.float32), my.astype(np.float32), interp, borderMode=cv2.BORDER_REFLECT).astype(np.float32)


def s2(cx, cy, w, x, y):
    """tasveer px -> screen px"""
    return W / 2 + (x - cx) * W / w, H / 2 + (y - cy) * W / w


def place(f, spr, x, y, s, light=None, al=1., rot=0., anchor=(.5, 1.)):
    """spr = premultiplied BGRA float. x,y anchor ki jagah"""
    h, w = spr.shape[:2]
    a = np.deg2rad(rot)
    M = np.float32([[s * np.cos(a), -s * np.sin(a), 0], [s * np.sin(a), s * np.cos(a), 0]])
    M[:, 2] = np.float32((x, y)) - M[:, :2] @ np.float32((w * anchor[0], h * anchor[1]))
    o = cv2.warpAffine(spr, M, (W, H), flags=cv2.INTER_AREA if s < .7 else cv2.INTER_LINEAR)
    if light is not None:
        o[..., :3] = light(o)
    A = o[..., 3:] * al
    return f * (1 - A) + o[..., :3] * al, A[..., 0]


def png(p):
    m = cv2.imread(p, -1).astype(np.float32)
    m[..., 3] /= 255
    m[..., :3] *= m[..., 3:]
    return m


def relight(key, rim, amb, L, rw=26, t=0.):
    """kirdar par roshni: andaruni gol pan + ek taraf ki roshan lakeer. L = roshni ki simt"""
    def g(o):
        a = o[..., 3]
        sm = cv2.resize(a, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
        b1, b2 = cv2.GaussianBlur(sm, (0, 0), rw / 4), cv2.GaussianBlur(sm, (0, 0), 26)
        hgt = b1 * .5 + b2
        gx, gy = cv2.Sobel(hgt, cv2.CV_32F, 1, 0, ksize=3), cv2.Sobel(hgt, cv2.CV_32F, 0, 1, ksize=3)
        nd = cv2.resize(-(gx * L[0] + gy * L[1]), (W, H), interpolation=cv2.INTER_LINEAR)
        side = np.clip(nd * 2.2 + .5, 0, 1)[..., None]
        M = np.float32([[1, 0, -L[0] * rw * .42], [0, 1, -L[1] * rw * .42]])
        sh = cv2.warpAffine(a, M, (W, H), borderMode=cv2.BORDER_REPLICATE)
        ed = cv2.GaussianBlur(np.clip(a - sh, 0, 1), (0, 0), 2.2)[..., None] * a[..., None]
        c = o[..., :3] * (np.float32(amb) * (1 - side) + np.float32(key) * side)
        return c + ed * np.float32(rim)
    return g


def over(f, m, col):
    m = m[..., None]
    return f * (1 - m) + np.float32(col) * m


def glow(f, x, y, r, col, a=1.):
    return f + np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (2 * r * r))[..., None] * np.float32(col) * a


# ------------------------------------------------ mahol
def fbm(seed, h=816, w=1920, n0=3):
    r = np.random.default_rng(seed)
    o, a = np.zeros((h, w), np.float32), 1.
    for n in (n0, n0 * 2, n0 * 4, n0 * 8, n0 * 16):
        g = np.pad(r.random((n, 2 * n), np.float32), 2, mode="wrap")
        q = cv2.resize(g, (w + 4 * w // (2 * n), h + 4 * h // n), interpolation=cv2.INTER_CUBIC)
        o += a * q[2 * h // n:2 * h // n + h, w // n:w // n + w]
        a *= .55
    return (o - o.min()) / (o.max() - o.min())


NA, NB = fbm(1), fbm(7)


def mist(t, sp=30.):
    a = np.roll(NA, int(t * sp), 1)
    b = np.roll(NB, -int(t * sp * .6), 1)
    return np.clip(a * b * 3.2 - .45, 0, 1)


RR = np.random.default_rng(5).random((900, 5))


def rain(f, t, n=420, a=.5, slant=.17, sp=1., lit=1.):
    """teen gehrai ki barish"""
    m = np.zeros((H, W), np.uint8)
    for i in range(n):
        x, y, z, p, q = RR[i]
        z = .35 + z ** 2 * 1.3
        L = 46 * z + 14
        Y = (y * (H + 300) + t * 2300 * sp * z * (.85 + .3 * p)) % (H + 300) - 150
        X = (x * (W + 500) - 250 + Y * slant + p * 60)
        cv2.line(m, (int(X * 8), int(Y * 8)), (int((X - L * slant) * 8), int((Y - L) * 8)), int(40 + 120 * min(1, z)), 1 if z < .9 else 2, cv2.LINE_AA, 3)
    return over(f, m.astype(np.float32) / 255 * a * (.55 + .45 * lit), (235, 215, 190))


def drops(f, t, y0, y1, n=60, a=.5):
    """zameen par chheente"""
    m = np.zeros((H, W), np.uint8)
    for i in range(n):
        p = (t * 3.1 + RR[i, 3] * 7) % 1
        c = int(t * 3.1 + RR[i, 3] * 7)
        r = np.random.default_rng(i * 977 + c)
        x, y = r.uniform(0, W), r.uniform(y0, y1)
        s = .5 + (y - y0) / max(1, y1 - y0)
        cv2.ellipse(m, (int(x), int(y)), (int(3 + 17 * p * s), int(1 + 5 * p * s)), 0, 0, 360, int(150 * (1 - p)), 1, cv2.LINE_AA)
        if p < .35:
            for d in (-1, 1):
                cv2.line(m, (int(x), int(y)), (int(x + d * 9 * p * 3 * s), int(y - 16 * s * np.sin(p / .35 * np.pi))), 150, 1, cv2.LINE_AA)
    return over(f, m.astype(np.float32) / 255 * a, (240, 225, 205))


def bolt(t0, seed, x0, x1, y1):
    r = np.random.default_rng(seed)
    P = [(x0, -20.)]
    while P[-1][1] < y1:
        k = (P[-1][1] + 20) / (y1 + 20)
        P.append((lerp(x0, x1, k) + r.normal() * 46, P[-1][1] + r.uniform(22, 58)))
    B = []
    for i in range(2, len(P) - 2):
        if r.random() < .38:
            q, d = [P[i]], r.choice((-1, 1))
            for _ in range(r.integers(3, 7)):
                q.append((q[-1][0] + d * r.uniform(14, 60), q[-1][1] + r.uniform(14, 44)))
            B.append(q)
    return P, B


def strike(f, d, B, a=1.):
    """aasmani bijli ki lakeer"""
    if not 0 <= d < .34:
        return f
    v = a * (1 if d < .09 else .25 if d < .14 else 1 if d < .2 else max(0, 1 - (d - .2) / .14))
    m = np.zeros((H, W), np.uint8)
    cv2.polylines(m, [np.int32(B[0])], False, 255, 6, cv2.LINE_AA)
    for q in B[1]:
        cv2.polylines(m, [np.int32(q)], False, 190, 2, cv2.LINE_AA)
    m = m.astype(np.float32) / 255
    g = cv2.resize(cv2.GaussianBlur(cv2.resize(m, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 9), (W, H)) * 3.2
    f = f + g[..., None].clip(0, 1) * np.float32((255, 190, 130)) * v
    return f * (1 - m[..., None] * v) + m[..., None] * v * 255


def fl(t, ts):
    """bijli ki roshni: do jhatke, phir dheere bujhna"""
    v = 0.
    for q, g in ts:
        d = t - q
        if 0 <= d < 1.3:
            v = max(v, g * (1. if d < .085 else .22 if d < .15 else .95 if d < .22 else .95 * np.exp(-(d - .22) * 4.2)))
    return v


def flick(t, s=0.):
    return 1 + .08 * np.sin(t * 13 + s) + .06 * np.sin(t * 23.7 + s * 2) + .05 * np.sin(t * 5.3 + s)


def dust(f, t, n=60, a=.5, col=(170, 205, 230), big=False):
    m = np.zeros((H, W), np.float32)
    for i in range(n):
        x, y, z, p, q = RR[i + 200]
        X, Y = (x * W + t * (q - .4) * 46) % W, (y * H - t * (6 + 22 * p)) % H
        s = (9 + 24 * z) if big else (1.1 + 2.6 * z)
        g = (.12 if big else .5) * (.35 + .65 * abs(np.sin(t * (.5 + p) + i)))
        x0, x1, y0, y1 = int(max(0, X - 3 * s)), int(min(W, X + 3 * s + 1)), int(max(0, Y - 3 * s)), int(min(H, Y + 3 * s + 1))
        if x1 > x0 and y1 > y0:
            m[y0:y1, x0:x1] += g * np.exp(-((xx[y0:y1, x0:x1] - X) ** 2 + (yy[y0:y1, x0:x1] - Y) ** 2) / (2 * s * s))
    return f + (m * a)[..., None] * np.float32(col)


def breath(f, t, ts, x, y, dx, dy, a=.5):
    """thand mein munh ki bhaap"""
    for q in ts:
        d = t - q
        if 0 < d < 1.5:
            r = 16 + 105 * (1 - np.exp(-d * 1.7))
            cx, cy = x + dx * (1 - np.exp(-d * 1.5)), y + dy * d
            m = np.exp(-(((xx - cx) / (r * 1.4)) ** 2 + ((yy - cy) / r) ** 2)) * (.25 + 1.2 * mist(d * 2 + q * 5, 90)) * ss(0, .18, d) * (1 - ss(.5, 1.5, d)) * a
            f = over(f, m.clip(0, .8), (235, 222, 205))
    return f


LEAF = [(-70, 760, 520, 74, -.5), (-50, 860, 560, 80, -.12), (1990, 800, 600, 84, .42), (1980, 900, 520, 76, .1), (1900, -60, 420, 60, -.95)]


def leaves(f, t, off, dark=(9, 7, 6)):
    """samne kone ke kele ke patte: beech ki dandi, kate hue kinare, hawa mein jhoolte hue"""
    m = np.zeros((H, W), np.uint8)
    u = np.linspace(0, 1, 60)
    for i, (bx, by, L, wd, an) in enumerate(LEAF):
        sd = 1 if bx < W / 2 else -1
        a = (an if sd > 0 else -an) + .05 * np.sin(t * 1.7 + i * 1.3) - sd * 0
        th = a + sd * (.75 * u ** 1.6 + .07 * u * np.sin(t * 2.6 + i))
        x = bx + off[0] + np.cumsum(np.cos(th)) * L / 60 * sd
        y = by + off[1] + np.cumsum(np.sin(th) * sd) * L / 60 - 0
        nx, ny = -np.sin(th) * sd, np.cos(th)
        w_ = wd * np.sin(np.pi * np.clip(u * .95 + .05, 0, 1)) ** .6
        for q in (-1, 1):
            cut = 1 - .5 * (np.sin(u * 47 + i * 2 + q) > .93)
            P = np.r_[np.c_[x, y], np.c_[x + nx * q * w_ * cut + 10 * np.cos(th), y + ny * q * w_ * cut + 10][::-1]]
            cv2.fillPoly(m, [np.int32(P * 8)], 255, cv2.LINE_AA, 3)
    m = cv2.GaussianBlur(m, (0, 0), 3.6).astype(np.float32) / 255
    return over(f, m * .98, dark)


def shake(f, dx, dy, a=0., z=1.):
    M = cv2.getRotationMatrix2D((W / 2, H / 2), a, z)
    M[:, 2] += (dx, dy)
    return cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def hand(t, a=3.):
    """haath mein pakre camera ki halki harkat"""
    return 0., 0.                                            # thehrao.py ka qanoon: screen lagataar nahi hilti



# ------------------------------------------------ waqt
A = lambda i, d=0.: LN[i]["t0"] + d
E = lambda i, d=0.: LN[i]["t1"] + d


def T(i, frag, nth=0, d=0.):
    ro = re.findall(r"[\w']+", LN[i]["ro"].lower())
    h = [j for j, q in enumerate(ro) if q.startswith(frag)]
    if not h:
        raise SystemExit(f"lafz nahi: {i} {frag}")
    w = LN[i]["w"]
    return w[min(len(w) - 1, round(h[min(nth, len(h) - 1)] * (len(w) - 1) / max(1, len(ro) - 1)))] + d


# ------------------------------------------------ sprites
_S = {}


def spr(n, fl=False, lv=0):
    k = (n, fl, lv)
    if k not in _S:
        if len(_S) > 70:
            for q in list(_S)[:25]:
                del _S[q]
        if lv:
            o = cv2.resize(spr(n, fl, lv - 1), None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)
        elif fl:
            o = spr(n)[:, ::-1].copy()
        else:
            o = png(f"sp/{n}.png")
        _S[k] = o
    return _S[k]


def put(f, n, x, y, s, light=None, rot=0., anchor=(.5, 1.), fl=False, al=1.):
    """n = naam ya tayyar tasveer"""
    if isinstance(n, str):
        lv = 0
        while s < .55 and lv < 3:
            s, lv = s * 2, lv + 1
        o = spr(n, fl, lv)
    else:
        o = n
    return place(f, o, x, y, s, light, al, rot, (1 - anchor[0], anchor[1]) if fl else anchor)


LIGHT = dict(
    warm=((.70, .86, 1.0), (50, 110, 190), (.42, .42, .46), (.1, -.95), 14), side=((.62, .80, 1.0), (60, 130, 215), (.34, .35, .40), (-.8, -.4), 16),
    cold=((1.0, .84, .76), (215, 165, 115), (.44, .36, .34), (.75, -.5), 16), dim=((.52, .46, .46), (120, 90, 70), (.26, .23, .23), (.6, -.6), 14),
    day=((.97, .98, 1.0), (120, 150, 170), (.74, .76, .80), (-.5, -.7), 12), old=((.62, .84, 1.0), (70, 130, 180), (.46, .58, .68), (.6, -.6), 12),
    fire=((.42, .74, 1.15), (40, 120, 235), (.14, .20, .30), (0., .9), 18), under=((.80, .86, .92), (90, 90, 230), (.24, .22, .25), (.1, .9), 20),
    fest=((.60, .82, 1.05), (60, 150, 235), (.46, .52, .62), (.2, -.9), 14), sil=None)


def lit(k, t=0., m=1.):
    if k is None or callable(k):
        return k
    if k == "sil":
        return lambda o: o[..., 3:] * np.float32((9, 6, 5))
    a, b, c, d, e = LIGHT[k]
    v = m * (flick(t) if k in ("warm", "side", "fire") else 1.)
    return relight(np.float32(a) * v, np.float32(b) * v, np.float32(c) * v, d, e)


def shadow(f, n, x, y, s, rot=0., anchor=(.5, 1.), fl=False, a=.7, bl=9):
    """deewar par saya"""
    _, A_ = put(np.zeros_like(f), n, x, y, s, None, rot, anchor, fl)
    m = cv2.resize(cv2.GaussianBlur(cv2.resize(A_, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), bl / 4), (W, H))
    return f * (1 - a * m)[..., None]


# ------------------------------------------------ chehra: asal drawings, munh aur palak doosri drawing se
EMO = dict(neu=("neu", "neu", "oo", "talk"), smi=("smi", "smi", "talk", "talk"), worry=("worry", "worry", "fear", "fear"), fear=("fear", "worry", "fear", "yell"), yell=("yell", "fear", "yell", "yell"),
           cry=("cry", "cry", "fear", "fear"), angry=("angry", "angry", "fear", "yell"), sus=("sus", "sus", "oo", "talk"), shut=("shut", "shut", "oo", "talk"), tired=("tired", "tired", "oo", "talk"))
EMO2 = dict(dulhan=dict(neu=("neu", "neu", "talk", "talk")), bride=dict(neu=("neu", "neu", "talk", "talk"), soft=("smi", "smi", "talk", "talk"), cold=("cold", "cold", "talk", "talk"), bgrin=("bgrin", "bgrin", "bgrin", "bgrin"), black=("black", "black", "talk", "talk")))
SPK = dict(haris="H", faisal="F", bareabba="B", bibijaan="J", sikandar="G")


def emask(ch, kind, shape):
    k = ("em", ch, kind)
    if k not in _S:
        C = SHEET[ch]
        cx, cy, rx, ry = C[kind]
        x, y = (cx - (C["hx"] - 53)) * 4, (cy - C["hy"][0]) * 4
        Y, X_ = np.mgrid[0:shape[0], 0:shape[1]].astype(np.float32)
        _S[k] = np.clip((1 - np.hypot((X_ - x) / (rx * 4), (Y - y) / (ry * 4))) / .26, 0, 1)[..., None]
    return _S[k]


def head(ch, base, mouth, lid):
    k = ("hd", ch, base, mouth, lid)
    if k not in _S:
        o = spr(f"h_{ch}_{base}").copy()
        C = SHEET[ch]
        if mouth != base:
            m = emask(ch, "mouth", o.shape) * (o[..., 3:] > .97)
            o = o * (1 - m) + spr(f"h_{ch}_{mouth}") * m
        if lid and base not in ("shut", "cry", "tear"):
            m = emask(ch, "eye", o.shape) * (o[..., 3:] > .97)
            o = o * (1 - m) + spr(f"h_{ch}_shut") * m
        y0 = (C["hneck"] - C["hy"][0] + 7) * 4               # neeche ka hissa jism mein ghul jata hai
        Y = np.arange(o.shape[0], dtype=np.float32)[:, None, None]
        o = o * np.clip(1 - (Y - y0) / 60, 0, 1)
        if ch in ("sameer", "ustad", "hina"):                # kandhon ke konay jism se aate hain, collar chehre se
            X_ = np.arange(o.shape[1], dtype=np.float32)[None, :, None]
            side = np.clip((np.abs(X_ - 212) - (27 if ch != "hina" else 22) * 4) / 26, 0, 1) * np.clip((Y - (C["hneck"] - C["hy"][0] - 7) * 4) / 22, 0, 1)
            if ch == "hina":
                side = side * (X_ < 212)                     # choti apni jagah rahe
            o = o * (1 - side)
        _S[k] = o
    return _S[k]


def lip(t):
    i = min(max(0, int(t * 12) * 2), len(LIP) - 1)           # 2 frame thehrao, haath se bani animation jaisa
    return LIP[i]


LIPS = LS.Lip(D["lines"], LIP)
MZ.SPR, MZ.LIP, MZ.WHO = spr, LIPS, dict()


def speaker(t):
    return next((q["s"] for q in D["lines"] if q["t0"] - .04 <= t <= q["t1"] + .05), None)


IRIS = dict(haris=(30, 48, 80), faisal=(38, 52, 70), bareabba=(170, 170, 165), bibijaan=(30, 40, 60), sikandar=(40, 58, 80))
_E = {}


def eyeset(ch):
    """aankhon ki jagah sheet ke 'yell' chehre se khud"""
    if ch not in _E:
        C, E_, sk = SHEET[ch], None, None
        if "yell" in C["hn"] and ch not in ("bareabba", "bibijaan"):          # motiya / boorhi aankhein: apni drawing hi
            cy = (C["eye"][1] - C["hy"][0]) * 4
            u = lambda n: np.dstack([spr(n)[..., :3] / np.maximum(spr(n)[..., 3:], .02), spr(n)[..., 3]])
            E_ = CH.dhoondo(u(f"h_{ch}_yell"), 212 + (C["eye"][0] - C["hx"]) * 4, cy, 36)
            if E_:
                cx = int((E_["c"][0][0] + E_["c"][1][0]) / 2)
                q = u(f"h_{ch}_neu")[int(cy + E_["r"] * 1.5):int(cy + E_["r"] * 2.1), int(E_["c"][0][0] - 22):int(E_["c"][0][0] + 12), :3]
                sk = np.median(q.reshape(-1, 3), 0)
        _E[ch] = (E_, sk)
    return _E[ch]


def shocked(t, ch):
    """is kirdar ko abhi jhatka laga hai? SCARE ke waqt, ya apne jumle ke shock lafz par"""
    z = [t - q for q, v in SCARE if 0 <= t - q < 3.2]
    for q in D["lines"]:
        if q["t0"] - .1 <= t <= q["t1"] + 1.5 and JZ.jazba(q["ro"]) == "shock":
            z.append(t - JZ.kab(q, q["w"], q["ro"]))
    z = [q for q in z if q >= 0]
    return min(z) if z else -1.


def face(f, ch, emo, x, y, s, t, light, rot=0., fl=False, talk=None, still=False, seed=0):
    """x,y = aankhon ke beech ki jagah (screen), s = sar ka naap (1 = 4x sheet)"""
    C = SHEET[ch]
    E_, sk = eyeset(ch)
    if E_ and not still and emo in ("neu", "worry", "fear", "smi"):                    # kahani ke hisaab se jazba khud
        L_ = next((q for q in D["lines"] if q["t0"] - .3 <= t <= q["t1"] + .6), None)
        j = JZ.jazba(L_["ro"], emo) if L_ else emo
        emo = {"shock": "fear"}.get(j, j) if emo == "neu" or j in ("fear", "shock") else emo
    d_ = shocked(t, ch) if E_ and not still and emo not in ("smi", "shut", "tired") else -1.
    J = CH.jhatka(d_) if 0 <= d_ < 3. else None
    e = EMO2.get(ch, {}).get(emo) or EMO.get(emo) or (emo,) * 4
    if J:
        e = (J[0],) * 4 if d_ < .9 else (J[0], J[0], "fear", "yell")
    mo = e[1]
    if (talk or (talk is None and speaker(t) == SPK[ch])) and not (J and d_ < .9):
        mo = LIPS.front(t, SPK[ch], e[1], e[2] if e[2] != "oo" else ("talk" if "talk" in C["hn"] else e[2]), "oo" if "oo" in C["hn"] else e[2], e[3])
    lid = 0. if still else EY.lid(t, seed, 1. if emo in ("fear", "yell") else 0.)
    if E_ and not still and e[0] not in ("shut", "cry"):
        k = ("gz", ch)
        look = (round(TH.ruk(t, seed + 3, 1., .7, 2.2, .09) * .8 * 4) / 4, 0.) if not J or d_ > 1.5 else (0., 0.)
        if talk or speaker(t) == SPK[ch]:
            look = (look[0] * .4, 0.)
        h = head(ch, e[0], mo, 0)
        h = np.dstack([h[..., :3] / np.maximum(h[..., 3:], .02), h[..., 3]]).astype(np.float32)
        pop, pu, fx = (J[1], J[2], J[5]) if J else (1.06, .85, .45) if emo in ("fear", "yell") else (1., 1., 0.)
        h = CH.aankhein(h, E_, e[0], (-look[0] if fl else look[0], 0.), pop, max(lid, J[3] if J else 0.), t, pu, IRIS.get(ch, (38, 62, 96)), sk, 50 if ch == "ustad" else None)
        h = CH.asar(h, E_, fx, t)
        h[..., :3] *= h[..., 3:]
        y = y - (J[4] if J else 0) * s
    else:
        h = head(ch, e[0], mo, int(lid > .5))
    if fl:
        h = h[:, ::-1]
    B = spr("b_" + ch)
    nx, ny = C["neck"]
    q = 1 if not fl else -1
    by = 0 if still else TH.saans(t)
    px, py = x - q * (C["eye"][0] - C["hx"]) * 4 * s, y + (C["hneck"] - C["eye"][1]) * 4 * s + by
    bs = 4 * s * C["r"] / 10
    k = ("bd", ch, fl)
    if k not in _S:
        o = B * np.clip((np.arange(B.shape[0], dtype=np.float32)[:, None, None] - 22) / 34, 0, 1)
        _S[k] = o[:, ::-1].copy() if fl else o
    B = _S[k]
    ax = (nx - max(0, nx - 62)) * 10 / B.shape[1]
    f, _ = place(f, B, px, py, bs, light, 1., 0., (1 - ax if fl else ax, 60 / B.shape[0]))
    a = np.deg2rad(rot)                                      # sar gardan se ghoomta hai
    f, _ = place(f, h, px, py, s, light, 1., rot, (.5, (C["hneck"] - C["hy"][0]) * 4 / h.shape[0]))
    return f


# ------------------------------------------------ bhoot ki laal aankhein (sprite ke hisse mein)
EYES = json.load(open("eyes.json")) if os.path.exists("eyes.json") else {}


def mon(f, n, x, y, s, t, light="under", rot=0., anchor=(.5, .5), fl=False, al=1., red=1., br=True):
    o = spr(n, fl)
    h, w = o.shape[:2]
    if br:
        pass
    f, _ = put(f, n, x, y, s, lit(light, t), rot, anchor, fl, al)
    for ex, ey in EYES.get(n, ()) if red else ():
        u, v = ((1 - ex if fl else ex) - (1 - anchor[0] if fl else anchor[0])) * w * s, (ey - anchor[1]) * h * s
        a = np.deg2rad(rot)
        px, py = x + u * np.cos(a) - v * np.sin(a), y + u * np.sin(a) + v * np.cos(a)
        r = .016 * w * s if n in ("m_grin", "m_jaw") else .010 * w * s
        g = red * al * (.75 + .25 * np.sin(t * 5.3))
        f = glow(f, px, py, r * 1.25, (26, 14, 190), .42 * g)
        f = glow(f, px, py, r * .3, (130, 100, 255), .9 * g)
    return f


def redeyes(f, x, y, gap, t, a=1.):
    for q in (-1, 1):
        f = glow(f, x + q * gap / 2, y, gap * .17, (30, 18, 190), .8 * a)
        f = glow(f, x + q * gap / 2, y, gap * .035, (170, 150, 255), 1.2 * a)
    return f


# ------------------------------------------------ likhai
HAND = [p for p in ("fonts/hand.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSerif-BoldItalic.ttf", "C:/Windows/Fonts/segoescb.ttf", "C:/Windows/Fonts/segoeuib.ttf") if os.path.exists(p)]
BOLD = os.environ.get("CAPFONT", "C:/Windows/Fonts/segoeuib.ttf")


def written(bg, L):
    """L = [(lafz, x, y, naap, rang, ghumao, kitna likha 0-1)] manzar ke px mein"""
    k = ("wr", bg, tuple(L))
    if k not in _I:
        for q in [q for q in _I if isinstance(q, tuple) and q[0] == "wr"][:-3]:
            del _I[q]
        m = up(bg).astype(np.float32)
        for tx, x, y, sz, col, rot, pr in L:
            F = ImageFont.truetype(BOLD if sz < 0 else HAND[0], abs(sz))
            b = F.getbbox(tx)
            im = Image.new("L", (b[2] + 40, b[3] + 40))
            ImageDraw.Draw(im).text((20, 10), tx, font=F, fill=255)
            q = np.array(im.rotate(rot, expand=True, resample=Image.BICUBIC)).astype(np.float32) / 255
            q[:, int(q.shape[1] * pr):] = 0
            x0, y0 = int(x - q.shape[1] / 2 if sz < 0 else x), int(y - q.shape[0] / 2)
            c = q[..., None] * .96
            z = m[y0:y0 + q.shape[0], x0:x0 + q.shape[1]]
            z[:] = z * (1 - c[:z.shape[0], :z.shape[1]]) + np.float32(col) * c[:z.shape[0], :z.shape[1]]
        _I[k] = m.clip(0, 255).astype(np.uint8)
    return _I[k]


# ------------------------------------------------ shots
SH, SCARE, TR, BLK, DREAD = [], [], [], [], []
Q = lambda v, p: lerp(v[0], v[1], p) if isinstance(v, tuple) else v
GR_ = dict(night=(.95, .86, .82), dark=(.42, .36, .36), black=(.12, .10, .11), day=(1.5, 1.42, 1.36), old=(.82, 1.10, 1.32), home=(1.5, 1.35, 1.3), warm=(1.25, 1.75, 2.1), n=(1., 1., 1.), reg=(1.1, 1.4, 1.6), hday=(2.1, 2.1, 2.2))
ZS = ((1., 0), (.70, .03), (.84, -.04), (.60, .0))


def seg(d, L, cut):
    n = max(1, int(np.ceil(L / cut)))
    k = int(np.clip(d / L * n, 0, n - 1))
    return k, float(np.clip(d / L * n - k, 0, 1))


def s(t0, bg, c0, c1=None, it=(), g="night", light=None, foc=None, post=None, wr=None, fogg=0., lamp=None, blur=0, ease=True, cut=4.9, mot=1, pre=None, hd=True):
    """manzar + kirdar. it = [(naam, x, y, h, {fl,l,m,dx,dy,rot,al,at})]"""
    light = light or {"dark": "dim", "day": "day", "old": "old", "home": "cold", "warm": "day", "hday": "day", "black": "dim"}.get(g, "warm")

    def zameen(q):                                              # chalne wala tasveer ke neeche se bahar na khara ho
        n, x, y, h, *o = q
        if not (o and (o[0].get("m") in ("walk", "run") or "do" in o[0]) and "_hands" not in n):
            return q
        z = lambda a, b: (min(a, 1462), b * (1 - .55 * max(0, a - 1462) / 1000))
        if isinstance(y, tuple) or isinstance(h, tuple):
            (y0, h0), (y1, h1) = z(Q(y, 0), Q(h, 0)), z(Q(y, 1), Q(h, 1))
            return (n, x, (y0, y1), (h0, h1), *o)
        return (n, x, *z(y, h), *o)
    it = [zameen(q) for q in it]

    def fn(d, L, t, i):
        k, p = seg(d, L, cut)
        P = float(np.clip(d / L, 0, 1))
        e = ss(0, 1, P) if ease else P
        cx, cy, w = [lerp(a, b, e) for a, b in zip(c0, c1 or (c0[0], c0[1], c0[2] * .93))]
        z, ox = JR.camera(d, L, cut, ZS)
        if L > cut:
            pas = float(np.clip((1 - z) / .16, 0, 1))             # 0 = poora manzar, 1 = kirdar par
            fx, fy = foc or ((Q(it[0][1], e), Q(it[0][2], e) - Q(it[0][3], e) * .62) if it else (cx, cy))
            w *= z
            cx, cy = lerp(cx, fx, .85 * pas) + ox * w, lerp(cy, fy, .8 * pas)
        hx, hy = hand(t, 2.2)
        cx, cy = cx + hx * w / W, cy + hy * w / W
        hh = w * H / W / 2
        for n, x, y, h, *o in it[:1] if hd else ():            # sar frame se bahar na ho
            if not n.startswith("m_") and "_sit" not in n:
                cy = min(cy, Q(y, e) - Q(h, e) - .03 * w + hh)
        for n, x, y, h, *o in it[:1]:                           # chalte waqt paon aur sar dono frame mein
            o = o[0] if o else {}
            if (o.get("m") in ("walk", "run") or "do" in o) and "_hands" not in n and o.get("paon", True):
                h_ = Q(h, e)
                w = min(float(up(bg).shape[1]), max(w, h_ * 1.24 * W / H))
                hh = w * H / W / 2
                cy = Q(y, e) - h_ * .5 + .01 * h_
        BW_ = up(bg).shape[1]
        cx, cy = float(np.clip(cx, min(w / 2, BW_ / 2), max(BW_ - w / 2, BW_ / 2))), float(np.clip(cy, min(hh, 756), max(1512 - hh, 756)))
        im = written(bg, [(*q[:6], round(float(np.clip((d - q[6]) / q[7], 0, 1)) * 20) / 20) if len(q) > 6 else (*q, 1.) for q in wr]) if wr else up(bg)
        f = shoot(im, cx, cy, w) * np.float32(GR_[g] if isinstance(g, str) else g)
        if blur:
            f = cv2.GaussianBlur(f, (0, 0), blur)
        S = lambda x, y: s2(cx, cy, w, x, y)
        if lamp:
            for x, y, r, a in lamp:
                X_, Y_ = S(x, y)
                f = glow(f, X_, Y_, r * W / w, (30, 105, 200), a * flick(t))
        if pre:
            f = pre(f, d, L, t, i, S, W / w)
        for n, x, y, h, *o in it:
            o = o[0] if o else {}
            if d < o.get("at", 0) or d > o.get("till", 1e9):
                continue
            g_ = MZ.kirdar(f, n, x, y, h, o, d, L, t, S, W / w, Q)
            if g_ is not None:
                f = g_
                continue
            x, y, h = Q(x, e) + o.get("dx", 0) * d, Q(y, e) + o.get("dy", 0) * d, Q(h, e)
            m, rot, sc = o.get("m", "idle"), o.get("rot", 0.), 1.
            if m == "idle":
                sc = 1.                                      # lehar band (poora jism kabhi nahi jhoolta)
            elif m == "shake":
                x, rot = x + 2.6 * np.sin(t * 47), rot + .5 * np.sin(t * 2)
            elif m == "walk":
                y, rot = y - 15 * abs(np.sin(t * 5.6)) * h / 1000, rot + 1.1 * np.sin(t * 5.6)
            elif m == "run":
                y, rot = y - 42 * abs(np.sin(t * 9.4)) * h / 1000, rot + 2.4 * np.sin(t * 9.4)
            if "cyc" in o:                                    # chaal ki sheet: 8 drawings baari baari (kaagaz wala sarakna nahi)
                n = o["cyc"][int(t * o.get("fps", 10)) % len(o["cyc"])]
            X_, Y_ = S(x, y)
            r = h / spr(n).shape[0] * W / w
            lt = lit(o.get("l", light), t)
            if m not in ("walk", "run", "ceil", "float") and o.get("l") != "ghost":
                f = ground(f, X_, Y_ - 4, spr(n).shape[1] * r * .5, .5 * o.get("al", 1.))
            if n.startswith("m_"):
                f = mon(f, n, X_, Y_, r, t, o.get("l", light), rot, o.get("an", (.5, 1.)), o.get("fl", False), o.get("al", 1.), o.get("red", 1.))
            else:
                f, _ = put(f, n, X_, Y_, r * sc, lt, rot, o.get("an", (.5, 1.)), o.get("fl", False), o.get("al", 1.))
        if post:
            f = post(f, d, L, t, i, S, W / w)
        if mot:
            f = dust(f, t, 26, .3)
        if fogg:
            f = over(f, mist(t) * ss(300, 780, yy) * fogg, (120, 104, 92))
        return f
    SH.append((t0, fn, bg, [q[0] for q in it]))


def ground(f, x, y, r, a=.55):
    return f * (1 - a * np.exp(-((xx - x) / max(r, 1)) ** 2 - ((yy - y) / max(r * .16, 1)) ** 2))[..., None]


BGC = dict(**{b: (2716, 756, 2300) for b in ("haveli_din", "haveli_raat", "sehan_din", "sehan_raat", "mehndi", "baramda", "kuan", "takhta", "kuan_neeche", "kuan_upar", "baithak", "baithak_andhera", "kothri", "darwaza", "kamra", "chhat", "sheesha", "farsh", "tandoor", "subah")}, shop=(1500, 720, 1500), window=(1344, 640, 1500), front=(1500, 760, 1500), home=(1250, 600, 1500), homeday=(1250, 600, 1500), homelit=(1250, 600, 1500), bazaar=(1400, 800, 1600), lane=(1300, 700, 1500), wedding=(1344, 640, 1500), ceiling=(1344, 700, 1700), register=(1344, 800, 1800), car=(1344, 700, 1600))


def k(t0, ch, emo, bg="shop", z=1.12, x=0, y=0, rot=0., fl=False, g="night", light=None, talk=None, still=False, bh=None, post=None, tr=0., emo2=None, push=.07, cut=4.9, bl=11):
    """chehra qareeb. emo2 = (waqt, jazba). bh = peeche kya hai: fn(f,d,L,t,i)"""
    light = light or {"dark": "dim", "day": "day", "old": "old", "home": "cold", "warm": "day", "hday": "day", "black": "dim"}.get(g, "side")

    def fn(d, L, t, i):
        j, p = seg(d, L, cut)
        zc, xc = JR.camera(d, L, cut, ((1., 0), (1.16, -70), (.94, 60), (1.22, 0)), 1.1)
        zz_ = z * (1 + push * float(np.clip(d / L, 0, 1))) * zc
        c = BGC[bg]
        kb = ("kb", bg, bl)
        if kb not in _I:
            _I[kb] = cv2.GaussianBlur(up(bg), (0, 0), bl)
        f = shoot(_I[kb], c[0] - xc * .4, c[1], c[2] * (1 - .05 * float(np.clip(d / L, 0, 1)))) * np.float32(GR_[g] if isinstance(g, str) else g) * .8
        if bh:
            f = bh(f, d, L, t, i)
        e = emo2[1] if emo2 and d >= emo2[0] else emo
        tx, ty = (tr * np.sin(t * 47), tr * .7 * np.sin(t * 53)) if tr else (0, 0)
        r = rot + (0 if still else TH.ruk(t, seed=len(ch), amp=1.5))
        C = SHEET[ch]
        q = (C["eye"][1] - C["hy"][0]) * 4 * zz_
        f = face(f, ch, e, W / 2 + x + xc + tx, max(330 + y, 60 + q * .86) + ty, zz_, t, lit(light, t), r, fl, talk, still, sum(map(ord, ch)) % 7)
        if post:
            f = post(f, d, L, t, i)
        return dust(f, t, 20, .28)
    SH.append((t0, fn, bg, [ch + ":" + emo]))


def m(t0, n, x=960, y=420, z=(1., 1.1), rot=0., light="under", bg="shop", g="black", fl=False, al=None, red=1., anchor=(.5, .5), tr=0., post=None, sway=0., bgc=None, bl=14, steps=None):
    """bhoot qareeb se"""
    def fn(d, L, t, i):
        p = float(np.clip(d / L, 0, 1))
        c = bgc or BGC[bg]
        kb = ("kb", bg, bl)
        if kb not in _I:
            _I[kb] = cv2.GaussianBlur(up(bg), (0, 0), bl) if bl else up(bg)
        f = shoot(_I[kb], c[0], c[1], c[2] * (1 - .05 * p)) * np.float32(GR_[g] if isinstance(g, str) else g)
        sc = H / spr(n).shape[0] * lerp(z[0], z[1], ss(0, 1, p))
        X_, Y_ = Q(x, p), Q(y, p)
        if steps:                                              # baalisht: ruk ruk kar aage
            u = d / steps[0]
            X_ += steps[1] * (int(u) + ss(0, .35, u % 1))
        f = mon(f, n, X_ + tr * np.sin(t * 51), Y_ + tr * np.sin(t * 43), sc, t, light, Q(rot, p) + sway * np.sin(t * 1.7), anchor, fl, 1. if al is None else Q(al, p), red)
        if post:
            f = post(f, d, L, t, i)
        return dust(f, t, 20, .25)
    SH.append((t0, fn, bg, [n]))


def prop(t0, n, z=(.8, .9), bg="shop", g="dark", light="side", x=960, y=430, rot=(0, 0), wig=0., wf=1., post=None, pul=None, fl=False):
    """haath ya cheez qareeb se. wig = ungliyon ki harkat (poora ghumana)"""
    def fn(d, L, t, i):
        p = float(np.clip(d / L, 0, 1))
        kb = ("kb", bg, 14)
        if kb not in _I:
            _I[kb] = cv2.GaussianBlur(up(bg), (0, 0), 14)
        c = BGC[bg]
        f = shoot(_I[kb], c[0], c[1], c[2]) * np.float32(GR_[g] if isinstance(g, str) else g)
        sc = H / spr(n).shape[0] * lerp(z[0], z[1], ss(0, 1, p))
        if pul:
            b = (d - pul) % .62 if d > pul else 9
            sc *= 1 + .05 * np.exp(-b * 9)
        r = lerp(rot[0], rot[1], ss(0, 1, p)) + wig * np.sin(t * 9 * wf) + wig * .6 * np.sin(t * 14.3 * wf)
        f = shadow(f, n, x + 40, y + 46, sc, r, (.5, .5), fl, .5, 26)
        f, _ = put(f, n, x, y, sc, lit(light, t), r, (.5, .5), fl)
        if post:
            f = post(f, d, L, t, i)
        return dust(f, t, 20, .3)
    SH.append((t0, fn, bg, [n]))


def armshadow(x0, y0, sc, rot=0., stp=(.62, 110), a=.72, fl=False):
    """deewar par ungliyon ka chalta hua saya"""
    def q(f, d, L, t, i, *_):
        u = d / stp[0]
        x = x0 + stp[1] * (int(u) + ss(0, .3, u % 1)) * (-1 if fl else 1)
        return shadow(f, "m_arm", x, y0 - 14 * abs(np.sin(np.pi * min(1, (u % 1) / .3))), H / spr("m_arm").shape[0] * sc, rot, (.95, .5), fl, a, 10)
    return q


def eyesfar(x, y, gap, a0=0., a1=1.):
    return lambda f, d, L, t, i, *_: redeyes(f, x, y, gap * (1 + .12 * d / L), t, lerp(a0, a1, ss(0, 1, d / L)))


def behind(n="m_grin", x=1450, y=420, z=.95, a=(0., .6), light="dim", red=1., rot=0.):
    return lambda f, d, L, t, i: mon(f, n, x, y, H / spr(n).shape[0] * z, t, light, rot, (.5, .5), False, lerp(a[0], a[1], ss(.1, .9, d / L)), red)


def chain(*F):
    def q(f, *a):
        for g in F:
            f = g(f, *a)
        return f
    return q


fade = lambda a, b: (lambda f, d, L, t, i, *_: f * lerp(a, b, ss(0, 1, d / L)))
exec(open("shots.py", encoding="utf-8").read())
SH.sort(key=lambda q: q[0])
TS = [q[0] for q in SH]


def shot(j, t, i):
    j = max(0, j)
    MZ.SAAMNE = {q.split(":")[0] for q in SH[j - 1][3] if ":" in q} | {q[:-6] for q in SH[j - 1][3] if q.endswith("_front")} if j else set()
    e = TS[j + 1] if j + 1 < len(SH) else D["dur"]
    return SH[j][1](max(0., t - TS[j]), max(.1, e - TS[j]), t, i)


def scene(i):
    t = i / FPS
    for t0, kd, *o in TR:
        u = X.DUR[kd]
        if t0 <= t < t0 + u:
            tc = t0 + u / 2
            j = bisect.bisect_right(TS, tc) - 1
            p = (t - t0) / u
            pa, pb = p < (.6 if kd == "match" else .51), p > (.4 if kd == "match" else .49)
            a_, b_ = shot(j - 1, t, i) if pa else None, shot(j, t, i) if pb else None
            z = np.zeros((H, W, 3), np.float32)
            a_, b_ = z if a_ is None else a_, z if b_ is None else b_
            f = X.lights_out(a_, b_, p, *o) if kd == "lights_out" else X.ink(a_, b_, p) if kd == "ink" else X.match(a_, b_, p, *o)
            break
    else:
        j = bisect.bisect_right(TS, t) - 1
        f = None
        for q in (j, j + 1):                                    # sab se qareeb wala jor
            if not 0 < q < len(SH):
                continue
            c = TS[q]
            la, lb = c - TS[q - 1], (TS[q + 1] if q + 1 < len(SH) else D["dur"]) - c
            same = SH[q][2].replace("lit", "").replace("day", "") == SH[q - 1][2].replace("lit", "").replace("day", "")
            m_ = JR.muddat(la, lb, same)
            hard = any(abs(c - v[0]) < .2 for v in SCARE) or any(v[0] - .1 <= c <= v[0] + X.DUR[v[1]] + .1 for v in TR) or any(a - .1 <= c <= b + .1 for a, b in BLK)
            if abs(t - c) < m_ / 2 and not hard:
                f = JR.ghulo(shot(q - 1, t, i), shot(q, t, i), (t - c) / m_ + .5, same)
                break
        if f is None:
            f = shot(j, t, i)
    for q in DREAD + [q[0] for q in SCARE]:
        if 0 < q - t < 1.6:
            f = X.dread(f, q - t)
    for q, v in SCARE:
        if 0 <= t - q < .9:
            f = X.scare(f, t - q, v, int(q))
    for a, b in BLK:
        if a <= t < b:
            f = f * 0
    return f


VG = 1 - .5 * ss(.5, 1.2, np.hypot((xx - W / 2) / (W / 2), (yy - H / 2) / (H / 2) * .78))[..., None]
GR = np.random.default_rng(1).normal(0, 1, (H + 160, W + 160)).astype(np.float32)
GR = cv2.GaussianBlur(GR, (0, 0), .8) * 6.5
def finish(f, t, i):
    f = np.clip(f, 0, 400)
    b = cv2.resize(np.clip(f - 150, 0, 255), (W // 8, H // 8), interpolation=cv2.INTER_AREA)      # roshan jagah ki chamak
    f = f + cv2.resize(cv2.GaussianBlur(b, (0, 0), 7), (W, H)) * .55
    l = (f @ np.float32((.11, .59, .3)))[..., None] / 255                                           # saaye neele, roshni garam
    f = f * (1 + (np.float32((.16, .02, -.1)) * (1 - l) ** 2 + np.float32((-.1, .01, .08)) * np.clip(l, 0, 1)))
    f = 255 * (1 - np.exp(-np.clip(f, 0, None) / 255 * 1.42)) / (1 - np.exp(-1.42)) * VG
    g = np.random.default_rng(i // 2).integers(0, 160, 2)
    return f + GR[g[0]:g[0] + H, g[1]:g[1] + W, None]



CC = dict(R=(245, 240, 228), H=(255, 214, 150), F=(170, 215, 255), B=(190, 235, 200), J=(235, 200, 160), G=(150, 230, 210))
CT = [q[0] for q in D["cap"]]
_c = {}


def full(i):
    t = i / FPS
    o = np.zeros((1080, W, 3), np.uint8)
    f = finish(scene(i), t, i)
    if t < .25:
        f = f * t / .25
    if t > D["dur"] - .6:
        f = f * max(0, (D["dur"] - t) / .6)
    o[BAR:BAR + H] = f.clip(0, 255).astype(np.uint8)
    j = bisect.bisect_right(CT, t) - 1
    if j >= 0 and t < D["cap"][j][1]:
        a, b, sp, tx = D["cap"][j]
        if j not in _c:
            _c.clear()
            im = Image.new("RGB", (W, BAR))
            ImageDraw.Draw(im).text((W / 2, 58), tx, font=ImageFont.truetype(BOLD, 52), fill=CC[sp], anchor="mm")
            _c[j] = np.array(im)[..., ::-1]
        o[BAR + H:] = (_c[j] * min(1, (t - a) / .1 + .2)).clip(0, 255).astype(np.uint8)
    return o


if os.environ.get("CLIP"):                                      # amal ka namoona: asal video ke baad, sirf clip mode mein
    z_ = D["dur"]
    s(z_, "sehan_din", (1344, 900, 2300), (1500, 900, 2100), [], g=(1.5, 1.35, 1.25), fogg=.35, cut=99)
    TS = sorted(q[0] for q in SH)
    D["dur"] += 16
if __name__ == "__main__":
    if sys.argv[1] == "list":
        for j, q in enumerate(SH):
            e = TS[j + 1] if j + 1 < len(SH) else D["dur"]
            print(j, round(q[0], 2), round(e - q[0], 2), q[2], q[3])
    elif sys.argv[1] == "test":
        a, n, w = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
        L = [(TS[j] + (TS[j + 1] if j + 1 < len(SH) else D["dur"])) / 2 for j in range(len(SH))] if w == "all" else [float(q) for q in w.split()]
        os.makedirs("parts", exist_ok=True)
        for j in range(a, len(L), n):
            try:
                im = full(int(L[j] * FPS))
            except Exception:
                import traceback
                traceback.print_exc()
                im = np.zeros((1080, W, 3), np.uint8)
            im = cv2.resize(im, (480, 270), interpolation=cv2.INTER_AREA)
            q = bisect.bisect_right(TS, L[j]) - 1
            cv2.putText(im, f"{q} {L[j]:.1f}", (5, 15), 0, .48, (0, 255, 255), 1, cv2.LINE_AA)
            cv2.imwrite(f"parts/{j:04d}.jpg", im, [1, 88])
    else:
        kk, n = int(sys.argv[1]), int(sys.argv[2])
        p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1920x1080", "-r", "24", "-i", "-", "-c:v", "libx264", "-threads", "1", "-preset", "fast", "-crf", "21", "-pix_fmt", "yuv420p", f"seg{kk}.mp4"], stdin=subprocess.PIPE)
        c_ = [int(float(q) * FPS) for q in os.environ.get("CLIP", f"0 {N / FPS}").split()]
        I_ = [i for a, b in zip(c_[::2], c_[1::2]) for i in range(a, b)]
        for i in I_[len(I_) * kk // n:len(I_) * (kk + 1) // n]:
            p.stdin.write(full(i).tobytes())
        p.stdin.close()
        sys.exit(p.wait())
