from safe import *
from pathlib import Path
from stripe_repair import repair_tifxyz_arrays

p = load(20260623143441)
w, m = fit(p)
del p
p = load(20260701183126)
y, x = np.meshgrid(
    np.arange(5, len(p) - 5), np.arange(36, p.shape[1] - 18, 100), indexing="ij"
)
y, x = y.ravel(), x.ravel()
ok = np.ones(len(y), bool)
for i in (0, 1, -1, 2, -2, 4, -4):
    for j in range(-5, 15):
        z = p[y + i, x + j, 2]
        ok &= ((z > 0) & (z < 27000)) | (z > 69000)
y, x = y[ok], x[ok]
print(len(y), flush=True)
true = target(p, y, x)
p[y[:, None], x[:, None] + np.arange(1, 9)] = -1
out, r, k = predict(p, y, x, w, m)
*b, stats = repair_tifxyz_arrays(*np.moveaxis(p, -1, 0))
pr = np.stack([c[y[:, None], x[:, None] + np.arange(1, 9)] for c in b], -1)
np.savez("jul", y=y, x=x, o=out, r=r, k=k, pr=pr, true=true)
print(stats)
