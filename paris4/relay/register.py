import os
from donor import *

p = load(20260623143441)
q = load(20260701183126)
tr = tree(q)
y, x = spans(p)
for s in ((-3200,) if os.getenv("PG_EXTRA_CONTROL") == "1" else [0, 20, -20, 32, -32, -4400]):
    out = []
    for idx in np.array_split(np.arange(len(y)), 24):
        a, b = y[idx], x[idx] + s
        rim = p[a[:, None], b[:, None] + np.array([-1, 0, 9, 10])]
        uv, res, ok = inv(q, rim, tr[1][tr[0].query(rim)[1]])
        out.append((uv, np.linalg.norm(res, axis=-1).max(1), ok.all(1)))
    u, r, valid = map(np.concatenate, zip(*out))
    np.savez("uv%d.npz" % s, y=y, x=x + s, u=u, r=r, valid=valid)
    print(s, valid.sum(), flush=True)
