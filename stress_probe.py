import numpy as np


def relax(q, m, steps=6):
    z = q.astype(float)
    edges = []
    for axis in (0, 1):
        u, v = (
            (np.s_[:-1, :], np.s_[1:, :])
            if axis == 0
            else (np.s_[:, :-1], np.s_[:, 1:])
        )
        touched = m[u] | m[v]
        target = np.median(np.linalg.norm(z[u] - z[v], axis=-1)[~touched])
        edges.append((u, v, target))
    for i in range(steps):
        update = np.zeros_like(z)
        for u, v, target in edges:
            d = z[v] - z[u]
            err = d * (
                1
                - target / np.maximum(np.linalg.norm(d, axis=-1, keepdims=True), 1.0e-9)
            )
            update[u] += err
            update[v] -= err
        z[m] += 0.2 * update[m]
    return z.astype(q.dtype)


def probe(p, mask, stock, v2):
    from atlas_scale import stretch

    for name in ("stock", "v2", "relax"):
        scores = []
        for t, m, b, q in zip(p, mask, stock, v2):
            z = relax(q, m, 24) if name == "relax" else (b if name == "stock" else q)
            scores.append(
                [np.linalg.norm(z[m] - t[m], axis=-1).mean(), stretch(t, z, m)]
            )
        print(name, len(scores), np.mean(scores, axis=0))


if __name__ == "__main__":
    for file in ("atlas_predictions.npz", "local.npz"):
        a = np.load(file)
        probe(a["p"], a["k"], a["stock"], a["v2"])
