from stripe_repair import repair_tifxyz_arrays
from bridge import *

p = load(20260623143441)
y, x = spans(p)
for off in [0, 20, -20]:
    a = p.copy()
    j = x + off
    valid = (target(p, y, j) > 0).all((1, 2))
    if off:
        a[y[valid, None], j[valid, None] + np.arange(1, 9)] = -1
    *b, stat = repair_tifxyz_arrays(*np.moveaxis(a, -1, 0))
    print(stat, flush=True)
    o = target(np.stack(b, -1), y, j)
    np.save(f"pr{off}", o)
