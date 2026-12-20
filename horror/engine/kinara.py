"""KINARA SAAF (user ka hukm 2026-12-21): kate hue kirdar ke kinare par hara/gulabi border na rahe.
saaf(o): o = BGRA float/uint8 (alpha 0-255). Kinare ki patli patti ko andar ke rang/kaali ink se milata hai."""
import cv2, numpy as np


def saaf(o, band=3, er=1):
    o = o.astype(np.float32).copy(); a = o[..., 3] / 255.
    if er:                                                      # alpha 1px andar: pink ka aakhri dhaga hat jaye
        a = np.minimum(a, cv2.erode(a, np.ones((2 * er + 1, 2 * er + 1), np.uint8)) * .6 + a * .4)
    inner = cv2.erode((a > .97).astype(np.uint8), np.ones((3, 3), np.uint8))
    edge = (a > .02) & (cv2.dilate((a < .97).astype(np.uint8), np.ones((2 * band + 1, 2 * band + 1), np.uint8)) > 0)
    c = o[..., :3]
    b, g, r = c[..., 0], c[..., 1], c[..., 2]
    g2 = np.minimum(g, (b + r) / 2 + 6)                         # hara: G kabhi R/B se zyada nahi
    mx = np.maximum(b, r); b2 = np.minimum(b, g2 * 1.12 + 8); r2 = np.minimum(r, g2 * 1.25 + 10)   # gulabi bhi nahi
    dark = np.minimum(np.dstack([b2, g2, r2]), 70) * (1 - a[..., None]) + np.dstack([b2, g2, r2]) * a[..., None]   # patli patti ink ki taraf
    c[edge] = dark[edge]
    o[..., :3] = c; o[..., 3] = a * 255
    return o
