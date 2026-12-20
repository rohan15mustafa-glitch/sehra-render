"""tasveer 4x saaf (anime6b). Manzar (chaura panorama) unchai 1512 tak, chaurai poori. Baqi 4x."""
import os, sys, time, cv2, numpy as np, onnxruntime as ort
s = ort.InferenceSession("anime6b.onnx", providers=["CPUExecutionProvider"]); T, P = 256, 16
def up(m):
    h, w = m.shape[:2]; a = cv2.copyMakeBorder(m, P, P + T, P, P + T, cv2.BORDER_REFLECT).astype(np.float32)[..., ::-1] / 255; R = np.zeros((h * 4, w * 4, 3), np.uint8)
    for y in range(0, h, T):
        for x in range(0, w, T):
            r = s.run(None, {"input": a[y:y + T + 2 * P, x:x + T + 2 * P].transpose(2, 0, 1)[None].copy()})[0][0].transpose(1, 2, 0)[4 * P:4 * (P + T), 4 * P:4 * (P + T), ::-1]
            R[y * 4:(y + T) * 4, x * 4:(x + T) * 4] = (r.clip(0, 1) * 255).round().astype(np.uint8)[:min(T, h - y) * 4, :min(T, w - x) * 4]
    return R
CH = ("s_", "h_", "run_", "walk_", "m_", "p_", "fg_", "2")
n = sys.argv[1]; t = time.time(); os.makedirs("up", exist_ok=True); m = up(cv2.imread(f"src9/{n}.jpg"))
if not n.startswith(CH): m = cv2.resize(m, (round(m.shape[1] * 1512 / m.shape[0]), 1512), interpolation=cv2.INTER_AREA)
cv2.imwrite(f"up/{n}.jpg", m, [1, 95]); print(n, m.shape, round(time.time() - t), "s")
