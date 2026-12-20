"""SHAPIT SEHRA: khud-ba-khud kaatna. Sheet ke har hisse ko alag karta hai (rang se), naam names.json se.
Pehli dafa (names.json khaali): sp/_<sheet>_<i>.png + grid1/grid2 numbers ke saath. Naam likhne ke baad: asal naam, chehre ek naap par, sheet.json."""
import os, sys, json, glob, cv2, numpy as np
sys.path.insert(0, "../engine")
from kinara import saaf
os.makedirs("sp", exist_ok=True)
NM = json.load(open("names.json")) if os.path.exists("names.json") else {}
SHEET = json.load(open("sp/sheet.json")) if os.path.exists("sp/sheet.json") else {}
def key(m, pick=None, all_=False):
    m = m.astype(np.float32)
    b, g, r = m[..., 0], m[..., 1], m[..., 2]
    p = (np.minimum(r, b) - g) / np.maximum(r, 70)
    pb = np.median(p[p > .3])
    a = 1 - np.clip((p - .12) / (pb * .8 - .12), 0, 1)
    B = np.median(m[p > pb * .93], 0)
    c = np.clip((m - (1 - a[..., None]) * B) / np.maximum(a[..., None], .12), 0, 255)
    near = cv2.dilate((a < .5).astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
    e = near & (p > .05)
    c[..., 0] = np.where(e, np.minimum(c[..., 0], c[..., 1] * 1.05 + 4), c[..., 0])
    c[..., 2] = np.where(e, np.minimum(c[..., 2], c[..., 1] * 1.5 + 8), c[..., 2])
    if not all_:
        n, l, st, _ = cv2.connectedComponentsWithStats((a > .35).astype(np.uint8))
        if pick:
            x, y = pick
            w = l[max(0, y - 60):y + 60, max(0, x - 40):x + 40]
            q = np.bincount(w[w > 0].ravel(), minlength=n)
            k = int(np.argmax(q)) if q.sum() else 1 + int(np.argmax(st[1:, 4]))
        else:
            k = 1 + int(np.argmax(st[1:, 4]))
        a = a * cv2.dilate((l == k).astype(np.uint8), np.ones((5, 5), np.uint8))
    return np.dstack([c, a * 255])




def save(n, o, crop=True):
    o = saaf(o).clip(0, 255).astype(np.uint8)
    o[o[..., 3] < 4] = 0
    if crop:
        ys, xs = np.where(o[..., 3] > 20)
        o = o[max(0, ys.min() - 6):ys.max() + 7, max(0, xs.min() - 6):xs.max() + 7]
    cv2.imwrite(f"sp/{n}.png", o, [cv2.IMWRITE_PNG_COMPRESSION, 2])
    return o


def parts(S, minf=.0012):
    """sheet ke alag alag hisse: [(box, ids)] row-wise tarteeb mein; LBL = component map"""
    global LBL
    o = key(S, all_=True); a = (o[..., 3] > 90).astype(np.uint8)
    j = cv2.dilate(a, np.ones((11, 11), np.uint8))
    n, LBL, st, _ = cv2.connectedComponentsWithStats(j)
    B = [[(st[i, 0], st[i, 1], st[i, 0] + st[i, 2], st[i, 1] + st[i, 3]), [i], st[i, 4]] for i in range(1, n) if st[i, 4] > .00015 * a.size]
    ch = True
    while ch:                                                   # chhota tukra (haath, laltain) apne kirdar se jure; bare (chehra) nahi
        ch = False
        for i in range(len(B)):
            for k in range(len(B)):
                if i == k: continue
                p, q = B[i][0], B[k][0]
                if B[k][2] > .22 * B[i][2]: continue
                ov = min(p[2], q[2]) - max(p[0], q[0]); gx = max(p[0], q[0]) - min(p[2], q[2]); gy = max(p[1], q[1]) - min(p[3], q[3])
                if (ov > 0 and gy < 30) or (gy < 0 and gx < 30):
                    B[i] = [(min(p[0], q[0]), min(p[1], q[1]), max(p[2], q[2]), max(p[3], q[3])), B[i][1] + B[k][1], B[i][2] + B[k][2]]; B.pop(k); ch = True; break
            if ch: break
    B = [b for b in B if b[2] > minf * a.size]
    B.sort(key=lambda b: (b[0][1] + b[0][3]) / 2); rows = []
    for b in B:
        if rows and abs((b[0][1] + b[0][3]) / 2 - np.mean([(q[0][1] + q[0][3]) / 2 for q in rows[-1]])) < .5 * (b[0][3] - b[0][1]): rows[-1].append(b)
        else: rows.append([b])
    return o, [(b[0], b[1]) for r in rows for b in sorted(r, key=lambda q: q[0][0])]


def crop(o, b, pad=10):
    (x0, y0, x1, y1), ids = b; h, w = o.shape[:2]; ya, yb, xa, xb = max(0, y0 - pad), min(h, y1 + pad), max(0, x0 - pad), min(w, x1 + pad)
    m = o[ya:yb, xa:xb].copy(); m[..., 3] *= np.isin(LBL[ya:yb, xa:xb], ids)
    return m


def label(m, t):
    a = m[..., 3:] / 255.; v = (m[..., :3] * a + np.float32((120, 170, 110)) * (1 - a)).astype(np.uint8)
    k = min(250 / v.shape[0], 230 / v.shape[1]); v = cv2.resize(v, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
    v = cv2.copyMakeBorder(v, 20, 250 - v.shape[0], 0, 232 - v.shape[1], cv2.BORDER_CONSTANT)
    cv2.putText(v, t, (3, 15), 0, .5, (0, 255, 255), 1, cv2.LINE_AA); return v


def grid(T, f):
    T = T + [np.zeros_like(T[0])] * (-len(T) % 12)
    cv2.imwrite(f, np.vstack([np.hstack(T[i:i + 12]) for i in range(0, len(T), 12)]), [1, 85])


HW, HC = 424, 760                                               # chehre ka canvas (4x px): chaurai, unchai


def heads(ch, L):
    """L = [(emo, rgba)] -> ek naap, ek jagah (template se mile hue). SHEET entry banata hai"""
    ws = [m.shape[1] for _, m in L]; k = 330 / np.median(ws)
    R = [(e, cv2.resize(m, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)) for e, m in L]
    ref = None; out = {}
    for e, m in R:
        c = np.zeros((HC, HW, 4), np.float32); h, w = m.shape[:2]
        x0, y0 = (HW - w) // 2, 40
        if ref is not None:
            g = cv2.cvtColor(m[..., :3].astype(np.uint8), cv2.COLOR_BGR2GRAY); t = ref[int(.12 * ref.shape[0]):int(.45 * ref.shape[0]), 40:-40]
            pad = cv2.copyMakeBorder(g, 50, 50, 50, 50, cv2.BORDER_REPLICATE)
            r = cv2.matchTemplate(pad, t, cv2.TM_CCOEFF_NORMED); _, v, _, (mx, my) = cv2.minMaxLoc(r)
            if v > .4: x0, y0 = rx0 + 40 - (mx - 50), ry0 + int(.12 * ref.shape[0]) - (my - 50)
        else:
            ref = cv2.cvtColor(m[..., :3].astype(np.uint8), cv2.COLOR_BGR2GRAY); rx0, ry0 = x0, y0; rh = h
        xa, ya = max(0, x0), max(0, y0); xb, yb = min(HW, x0 + w), min(HC, y0 + h)
        c[ya:yb, xa:xb] = m[ya - y0:yb - y0, xa - x0:xb - x0]
        out[e] = c
    for e, c in out.items(): save(f"h_{ch}_{e}", c, False)
    ey, my, ny = ry0 + .43 * rh, ry0 + .66 * rh, ry0 + .76 * rh
    return dict(hx=53, dx=107, hy=[0, HC / 4], hn=list(out), eye=[53, ey / 4, 22, 7], mouth=[53, my / 4, 11, 7], hneck=ny / 4, hw=330)


def body(ch, m, C):
    """front pose se qareeb wale scene ka jism (10x, gardan (620,60) par) + r"""
    a = m[..., 3] > 90; h = a.shape[0]; wd = a.sum(1)
    top = np.argmax(wd > 0); hh = h - top
    hw = np.median(wd[top + int(.04 * hh):top + int(.11 * hh)])
    nb = top + int(.12 * hh) + int(np.argmin(wd[top + int(.12 * hh):top + int(.2 * hh)]))
    xs = np.where(a[nb])[0]; nx = int((xs.min() + xs.max()) / 2) if len(xs) else m.shape[1] // 2
    r = C["hw"] / max(hw, 1)
    c = cv2.copyMakeBorder(m, 600, 2000, 600, 600, cv2.BORDER_CONSTANT, value=0)
    y0, x0 = nb + 600 - 24, nx + 600 - 248
    B = c[y0:y0 + 464, x0:x0 + 496]
    B = cv2.resize(B, None, fx=2.5, fy=2.5, interpolation=cv2.INTER_CUBIC)
    save(f"b_{ch}", B, False)
    C.update(neck=[62, 6], r=float(r))


ALIAS = dict(sus="worry", angry="fear", tired="sad", oo="talk", laugh="smi", horror="yell", sad="cry", talk="neu", smi="neu", worry="neu", fear="worry", yell="fear", cry="sad", shut="neu")


if __name__ == "__main__":
    G1, G2 = [], []
    for f in sorted(glob.glob("up/*.jpg")):
        n = os.path.basename(f)[:-4]
        if n.startswith(("s_", "h_", "run_", "walk_")):
            o, B = parts(cv2.imread(f)); nm = NM.get(n, {})
            for i, b in enumerate(B):
                q = nm.get(str(i)); m = crop(o, b)
                if q is None:
                    save(f"_{n}_{i}", m); (G2 if n.startswith("h_") else G1).append(label(m, f"{n} {i}"))
                elif q != "-":
                    NM.setdefault("_got", {})[f"{n}:{q}"] = m
        elif n.startswith(("m_", "p_", "fg_")):
            im = cv2.imread(f)
            try: o = key(im, all_=n.startswith(("p_mehman", "fg_", "m_haath", "m_k_aankh", "m_k_raakh")))
            except ValueError: o = np.dstack([im.astype(np.float32), np.full(im.shape[:2], 255, np.float32)])   # pink nahi: poori tasveer
            if max(o.shape[:2]) > 3600: o = cv2.resize(o, None, fx=.6, fy=.6, interpolation=cv2.INTER_AREA)
            G2.append(label(save(n, o), n))
    got = NM.pop("_got", {})
    if got:
        chars = sorted({k.split(":")[0].split("_", 1)[1] for k in got if k.startswith(("s_", "h_"))} - {"bhoot"})
        for k, m in got.items():
            s, q = k.split(":")
            if q.startswith("h:"): continue
            if not (q.startswith("H_")):
                G1.append(label(save(q, m), q))
        for ch in chars:
            L = [(k.split(":")[1][2:], m) for k, m in got.items() if k.split(":")[1].startswith("H_") and k.split(":")[1][2:].split("|")[0] and k.split(":")[0].endswith(ch)]
            if not L: continue
            C = heads(ch, L)
            for e in list(ALIAS):                                   # jo chehra na bana ho, us ki jagah qareeb wala
                if not os.path.exists(f"sp/h_{ch}_{e}.png"):
                    d = e
                    while not os.path.exists(f"sp/h_{ch}_{d}.png") and d in ALIAS: d = ALIAS[d]
                    if os.path.exists(f"sp/h_{ch}_{d}.png"):
                        import shutil; shutil.copy(f"sp/h_{ch}_{d}.png", f"sp/h_{ch}_{e}.png")
            C["hn"] = sorted({os.path.basename(p)[3 + len(ch):-4] for p in glob.glob(f"sp/h_{ch}_*.png")})
            fr = cv2.imread(f"sp/{ch}_front.png", cv2.IMREAD_UNCHANGED)
            if fr is not None: body(ch, fr.astype(np.float32), C)
            SHEET[ch] = C
            for e in C["hn"]:
                v = cv2.imread(f"sp/h_{ch}_{e}.png", cv2.IMREAD_UNCHANGED).astype(np.float32)
                cv2.line(v, (0, int(C["eye"][1] * 4)), (HW, int(C["eye"][1] * 4)), (0, 255, 0, 255), 2); cv2.line(v, (0, int(C["mouth"][1] * 4)), (HW, int(C["mouth"][1] * 4)), (0, 0, 255, 255), 2)
                G2.append(label(v, f"{ch} {e}"))
        json.dump(SHEET, open("sp/sheet.json", "w"), indent=0)
    if G1: grid(G1, "grid1.jpg")
    if G2: grid(G2, "grid2.jpg")
    print("hisse", len(G1), len(G2))
