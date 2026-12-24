from bridge import *
from sklearn.ensemble import ExtraTreesRegressor


def signals(f):
    return np.linalg.norm(f, axis=-1)


def fit(p):
    # Only far-left intact columns supply the training examples.
    crop = p[:, :4400]
    w = train(crop)
    rng = np.random.default_rng(25)
    y = rng.integers(5, len(crop) - 5, 40000)
    x = rng.integers(6, crop.shape[1] - 16, len(y))
    m = (
        np.minimum.reduce(
            [
                crop[y + i, x + j, 0]
                for i in [0, 1, -1, 2, -2, 4, -4]
                for j in range(-5, 15)
            ]
        )
        > 0
    )
    y, x = y[m], x[m]
    f, z = feat(crop, y, x)
    err = np.linalg.norm(z + w.T @ f - target(crop, y, x), axis=-1).max(1)
    model = ExtraTreesRegressor(
        n_estimators=32, min_samples_leaf=24, random_state=24, n_jobs=2
    ).fit(signals(f), err)
    return w, model


def predict(p, y, x, w, model):
    f, z = feat(p, y, x)
    out = (z + w.T @ f).astype("f")
    risk = model.predict(signals(f))
    chain = np.concatenate([p[y, x][:, None], out, p[y, x + 9][:, None]], 1)
    d = np.diff(chain, axis=1)
    chord = chain[:, -1] - chain[:, 0]
    step = np.linalg.norm(d, axis=-1)
    ok = (
        (np.abs(f) < 100).all((1, 2))
        & (np.linalg.norm(chord, axis=-1) > 150)
        & (np.linalg.norm(chord, axis=-1) < 204)
        & (step.min(1) > 13)
        & (step.max(1) < 27)
        & ((d * chord[:, None]).sum(2) > 0).all(1)
        & (out > 0).all((1, 2))
    )
    return out, risk, ok


if __name__ == "__main__":
    p = load(20260623143441)
    y, x = spans(p)
    w, m = fit(p)
    for shift in [0, 20, -20]:
        j = x + shift
        o, r, k = predict(p, y, j, w, m)
        pr = np.load(f"pr{shift}.npy")
        gt = target(p, y, j)
        good = (pr > 0).all((1, 2))
        if shift:
            good &= (gt > 0).all((1, 2))
        print(shift, len(y), good.sum(), k.sum(), (good & k).sum(), flush=True)
        if not shift:
            np.save("w.npy", w)
        np.savez(f"safe{shift}", o=o, r=r, k=k)
