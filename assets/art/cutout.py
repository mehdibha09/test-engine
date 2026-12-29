"""Split a green-screen pose sheet into transparent PNG cutouts (reading order)."""
import sys, numpy as np, cv2

def cutout(src, prefix, expect=4):
    img = cv2.imread(src)
    b, g, r = [c.astype(np.float32) for c in cv2.split(img)]
    key = g - np.maximum(r, b)                      # greenness
    alpha = np.clip((90 - key) / 60, 0, 1)
    g2 = np.minimum(g, np.maximum(r, b) + 12)       # de-spill
    rgba = cv2.merge([b, g2, r, alpha * 255]).astype(np.uint8)
    solid = (alpha > 0.5).astype(np.uint8)
    solid = cv2.morphologyEx(solid, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    n, lab, st, cen = cv2.connectedComponentsWithStats(solid)
    big = sorted(range(1, n), key=lambda i: -st[i, 4])[:expect]
    # attach small parts (ice axe, chair leg) to the nearest big component
    owner = {i: i for i in big}
    for i in range(1, n):
        if i in owner or st[i, 4] < 60:
            continue
        def gap(j):
            x, y, w, h = st[j, :4]
            cx, cy = cen[i]
            return max(x - cx, 0, cx - x - w) + max(y - cy, 0, cy - y - h)
        owner[i] = min(big, key=gap)
    h = img.shape[0]
    big.sort(key=lambda i: (cen[i][1] > h / 2, cen[i][0]))
    for k, root in enumerate(big):
        mask = np.isin(lab, [i for i, o in owner.items() if o == root]).astype(np.uint8)
        mask = cv2.dilate(mask, np.ones((5, 5), np.uint8))
        out = rgba.copy(); out[..., 3] = out[..., 3] * mask
        ys, xs = np.nonzero(out[..., 3] > 20)
        cv2.imwrite(f"{prefix}_{k}.png", out[ys.min():ys.max() + 1, xs.min():xs.max() + 1])
        print(prefix, k, xs.max() - xs.min(), ys.max() - ys.min())

if __name__ == "__main__":
    cutout(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 4)
