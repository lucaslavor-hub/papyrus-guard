from relay import *
import csv

a = cv2.imread("20260623143441.jpg", 0)
b = cv2.imread("20260701183126.jpg", 0)
with open("shifted.csv", "w") as f:
    out = csv.writer(f, lineterminator="\n")
    out.writerow(["dy", "eligible", "accepted"])
    for dy in [0, 8, -8, 24, -24, 62, -62, 250, -250]:
        c = np.roll(b, dy, axis=0)
        n = k = 0
        for _, _, _, _, _, ok, accept, score, control, uv in maps(0, a, c):
            valid = ok & (uv[:, 0, 1] > 400) & (uv[:, 0, 1] < len(b) - 400)
            n += valid.sum()
            k += (valid & accept & (control - score > 15)).sum()
        out.writerow([dy, n, k])
