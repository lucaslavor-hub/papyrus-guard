from trial import *
import time, resource

s = sys.argv[1]
p = np.load("local.npz")
v = p["p"].copy()
v[p["k"]] = -1
for j in range(4):
    t = time.perf_counter()
    b = batch(s, v)
    dt = time.perf_counter() - t
    if j:
        assert np.array_equal(b, p[{"up": "stock", "work": "v1", "next": "v2"}[s]])
        print(s, j, round(dt, 5), sep=",", flush=True)
