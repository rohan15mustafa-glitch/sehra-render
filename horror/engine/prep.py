"""Sheet se ek pose: 4x saaf, pink hata kar kirdar/<naam>.png + out/<naam>_grid.png (nuqte parhne ke liye).
python prep.py <sheet.jpg> <naam> x0 y0 x1 y1 [mitao x0,y0,x1,y1 ...]   (sheet ke px; mitao = paas wale pose ke tukre)"""
import os, sys, cv2, numpy as np, onnxruntime as ort
H_ = os.path.dirname(os.path.abspath(__file__)); cv2.setNumThreads(2)
sh, naam = sys.argv[1:3]; x0, y0, x1, y1 = map(int, sys.argv[3:7]); im = cv2.imread(sh); bg = np.median(im[2:14].reshape(-1, 3), 0); im = im.copy()
for m in sys.argv[7:]: a, b, c, d = map(int, m.split(',')); im[b:d, a:c] = bg
a = im[y0:y1, x0:x1]; h, w = a.shape[:2]; P = 16; o = ort.SessionOptions(); o.intra_op_num_threads = 2
s = ort.InferenceSession(f'{H_}/../jora/anime6b.onnx', o, providers=['CPUExecutionProvider'])
N = 256; pad = cv2.copyMakeBorder(a, P, P+N, P, P+N, cv2.BORDER_REFLECT).astype(np.float32)[..., ::-1]/255; r = np.zeros(((h+N)*4, (w+N)*4, 3), np.float32)
for y in range(0, h, N):                      # tukron mein, memory kam
    for x in range(0, w, N): q = s.run(None, {'input': pad[y:y+N+2*P, x:x+N+2*P].transpose(2, 0, 1)[None].copy()})[0][0].transpose(1, 2, 0)[4*P:4*(P+N), 4*P:4*(P+N), ::-1]; r[y*4:(y+N)*4, x*4:(x+N)*4] = q
r = r[:h*4, :w*4].clip(0, 1)*255
al = np.clip((np.linalg.norm(r-bg, axis=2)-38)/60, 0, 1); fg = np.where(al[..., None] > .02, (r-bg*(1-al[..., None]))/np.maximum(al[..., None], .05), 0).clip(0, 255)
pk = np.minimum(fg[..., 2], fg[..., 0])-fg[..., 1]; m = (cv2.dilate((al < .95).astype(np.uint8), np.ones((5, 5))) > 0) & (pk > 18); fg[m] = fg[m].min(1, keepdims=True)*.6
cv2.imwrite(f'{H_}/kirdar/{naam}.png', np.dstack([fg, al*255]).astype(np.uint8)); v = (fg*al[..., None]+np.float32([0, 190, 0])*(1-al[..., None])).astype(np.uint8); v = cv2.resize(v, None, fx=1.6, fy=1.6)
for i in range(0, h*4, 20): q = i % 100 == 0; cv2.line(v, (0, int(i*1.6)), (v.shape[1], int(i*1.6)), (255, 0, 0) if q else (200, 120, 60), 2 if q else 1); cv2.putText(v, str(i), (0, int(i*1.6)+11), 0, .4, (0, 0, 255), 1)
for i in range(0, w*4, 20): q = i % 100 == 0; cv2.line(v, (int(i*1.6), 0), (int(i*1.6), v.shape[0]), (255, 0, 0) if q else (200, 120, 60), 2 if q else 1); cv2.putText(v, str(i), (int(i*1.6), 10), 0, .35, (0, 0, 255), 1)
cv2.imwrite(f'{H_}/out/{naam}_grid.png', v); print(naam, v.shape)
