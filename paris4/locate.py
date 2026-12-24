from donor import *

p = load(20260623143441)
q = load(20260701183126)
tr = tree(q)
y, x = spans(p)
w = np.load("w.npy")
print("separation", np.diff(np.unique(x)).min(), flush=True)
a = []
for i in range(0, len(y), 5000):
    s = slice(i, i + 5000)
    loc, n, k, r, _ = transfer(p, y[s], x[s], q, tr)
    a.append([loc, n, k, r])
loc, n, k, r = [np.concatenate(t) for t in zip(*a)]
np.savez("reg.npz", y=y, x=x, loc=loc, n=n, k=k, r=r)
runs = []
for j in np.unique(x):
    rows = y[(x == j) & k]
    for b in np.split(rows, np.flatnonzero(np.diff(rows) > 1) + 1):
        if len(b):
            runs.append((len(b), j, b[0]))
print(sorted(runs, reverse=True)[:5])
