"""Har horror video ke pakke transitions aur darr ke effects (user ka hukm, 2026-12-20).
Frame = numpy (H, W, 3) BGR 0-255, kisi bhi naap ka. Sab ek hi frame lete aur dete hain, is liye kisi bhi engine mein chalte hain.

  lights_out(A, B, p, src)   batti bujhna: A ki laltain kaanpti hai, bujhti hai, jalti hai to B (bhoot saamne). 1.4 sec
  ink(A, B, p)               siyahi phailti hai, phir naya scene khulta hai. 1.2 sec. Purani yaad, khwab, jagah badalna
  match(A, B, p, ca, cb)     gol cheez se gol cheez (chaand -> aankh). ca, cb = us ki jagah px. 1.0 sec
  scare(f, d, s)             jhatka: d = jhatke ke baad ke sec, s = taqat 0-1. Screen kaanpti hai + kinaron se roshni ki lakeerein. 0.9 sec
  dread(f, d)                jhatke se pehle: d = jhatke mein kitne sec baqi (1.6 -> 0), kinare andhere, aakhri .5 sec camera saakit
p hamesha 0 -> 1. Chamak ki had: 1 sec mein 3 se zyada roshan/andhera nahi, is liye muddat kam mat karo.
"""
import cv2
import numpy as np

DUR = dict(lights_out=1.4, ink=1.2, match=1.0, scare=.9, dread=1.6)
_G = {}


def _ss(a, b, x):
    q = np.clip((x - a) / (b - a), 0, 1)
    return q * q * (3 - 2 * q)


def _grid(h, w):
    if (h, w) not in _G:
        y, x = np.mgrid[0:h, 0:w].astype(np.float32)
        r = np.random.default_rng(4)
        n, a = np.zeros((h, w), np.float32), 1.
        for k in (3, 6, 12, 24, 48):
            n += a * cv2.resize(r.random((k + 1, 2 * k + 1), np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
            a *= .55
        _G[(h, w)] = y, x, (n - n.min()) / (n.max() - n.min())
    return _G[(h, w)]


def lights_out(A, B, p, src=None):
    """do dafa kaanpna, band, kaala, phir B ek dafa jhapak kar jal uthta hai"""
    h, w = A.shape[:2]
    y, x, _ = _grid(h, w)
    sx, sy = src or (w * .5, h * .4)
    T = [(0, 1.), (.07, .45), (.14, .95), (.26, .9), (.32, .0), (.56, .0), (.60, .75), (.68, .3), (.80, 1.), (1., 1.)]
    v = float(np.interp(p, *zip(*T)))
    f = (A if p < .5 else B).astype(np.float32)
    near = np.exp(-((x - sx) ** 2 + (y - sy) ** 2) / (2 * (.42 * w) ** 2))[..., None]
    o = f * np.clip(v * (.35 + .65 * v) + near * v * (1 - v) * .9, 0, 1)
    if .28 < p < .5:                                        # bujhi batti ka laal angaara
        e = np.exp(-((x - sx) ** 2 + (y - sy) ** 2) / (2 * (.006 * w) ** 2))[..., None] * (1 - _ss(.3, .48, p))
        o = o + e * np.float32((20, 70, 235))
    return o


def ink(A, B, p, c=(.5, .5)):
    """siyahi kinaron se andar aati hai, phir beech se naya scene khulta hai"""
    h, w = A.shape[:2]
    y, x, n = _grid(h, w)
    r = np.hypot((x - w * c[0]) / w, (y - h * c[1]) / h * .62) / .64
    if p < .5:
        F, q, f = (1 - r) * .62 + n * .5, _ss(0, 1, p / .46) * 1.25 - .08, A
        m = np.clip((F - q) / .035, 0, 1)                   # 1 = abhi scene baqi
        wet = np.clip((F - q) / .14, 0, 1)
    else:
        F, q, f = r * .62 + n * .5, _ss(0, 1, (p - .54) / .46) * 1.25 - .08, B
        m = np.clip((q - F) / .035, 0, 1)
        wet = np.clip((q - F) / .14, 0, 1)
    return f.astype(np.float32) * (m * (.45 + .55 * wet))[..., None] + np.float32((10, 6, 6)) * (1 - m)[..., None]


def match(A, B, p, ca, cb):
    """A mein ca par ghuso, B mein cb se bahar niklo"""
    h, w = A.shape[:2]

    def z(f, c, s):
        k = min(1., (s - 1) / 2.2)                          # gehra jate hue woh cheez screen ke beech aati hai
        tx, ty = c[0] + (w / 2 - c[0]) * k, c[1] + (h / 2 - c[1]) * k
        return cv2.warpAffine(f.astype(np.float32), np.float32([[s, 0, tx - s * c[0]], [0, s, ty - s * c[1]]]), (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    a = z(A, ca, 1 + 4.2 * min(1, p / .55) ** 2.4) if p < .6 else None
    b = z(B, cb, 1 + 4.2 * (1 - min(1, max(0, p - .45) / .55)) ** 2.4) if p > .4 else None
    if a is None or b is None:
        return b if a is None else a
    k = float(_ss(.4, .6, p))
    return a * (1 - k) + b * k


def scare(f, d, s=1., seed=0, col=(235, 215, 205)):
    """kaanpti screen + kinaron se lakeeron wali roshni. Ek hi chamak jo dheere bujhti hai"""
    if not 0 <= d < .9:
        return f
    h, w = f.shape[:2]
    y, x, _ = _grid(h, w)
    e = np.exp(-d * 4.6) * (1 - _ss(.7, .9, d)) * s
    j = .02 * w * e
    M = cv2.getRotationMatrix2D((w / 2, h / 2), 1.8 * e * np.sin(d * 71 + 1), 1 + .06 * min(1., e * 4))
    M[:, 2] += (j * np.sin(d * 97 + seed), j * .8 * np.sin(d * 83 + 2 + seed))
    o = cv2.warpAffine(f.astype(np.float32), M, (w, h), borderMode=cv2.BORDER_REFLECT)
    r = np.random.default_rng(seed * 1000 + int(d * 12))
    m = np.zeros((h // 2, w // 2), np.uint8)
    for th in r.uniform(0, 2 * np.pi, 90):
        a, q = r.uniform(.62, 1.0), r.uniform(.004, .016)
        P = [(w / 4 * (1 + np.cos(th) * a), h / 4 * (1 + np.sin(th) * a * 1.05))] + [(w / 4 + np.cos(th + k * q) * w * .7, h / 4 + np.sin(th + k * q) * w * .7) for k in (-1, 1)]
        cv2.fillPoly(m, [np.int32(P)], int(r.uniform(90, 230)), cv2.LINE_AA)
    g = cv2.resize(cv2.GaussianBlur(m, (0, 0), 1.6), (w, h)).astype(np.float32) / 255
    k = np.hypot((x - w / 2) / (w / 2), (y - h / 2) / (h / 2))
    g = np.clip(g * .75 + .4 * _ss(.75, 1.35, k), 0, 1) * _ss(.55, .95, k) * e
    return o * (1 - g[..., None]) + np.float32(col) * g[..., None]


def dread(f, d):
    """jhatke se pehle kinare andhere hote jate hain"""
    h, w = f.shape[:2]
    y, x, _ = _grid(h, w)
    k = np.hypot((x - w / 2) / (w / 2), (y - h / 2) / (h / 2))
    return f * (1 - .72 * float(1 - _ss(.2, 1.6, d)) * _ss(.35, 1.15, k))[..., None]
