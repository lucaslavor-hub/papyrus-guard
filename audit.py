from evaluate import *
from papyrus_guard import repair


def audit():
    r, p, k = build()
    a, b, c = additional(r)
    P = np.concatenate([p, b])
    K = np.concatenate([k, c])
    q = P.copy()
    q[K] = -1
    df = pd.read_csv("scores.csv", dtype={"segment": str})
    assert [list(v) for v in df.iloc[:, :5].values] == r + a
    states = []
    err = []
    severe = []
    for j, (m, v, z) in enumerate(zip(K, q, P)):
        out, changed, rows = repair(v)
        assert len(rows) == 1 and np.array_equal(out[~m], z[~m])
        states.append(rows[0][-1])
        if changed.any():
            assert np.array_equal(changed, m)
            e = np.linalg.norm(out[m] - z[m], axis=1)
            assert abs(e.mean() - df.v2[j]) < 0.003
            err.append(e.mean())
            severe.append(sum(e > 4))
        else:
            err.append(None)
            severe.append(None)
    df["decision"] = states
    df["portable"] = err
    df["portable_bad"] = severe
    df.to_csv("audit.csv", index=False)
    for d in [df[:189], df[189:]]:
        print(
            d.decision.value_counts(), d.groupby("decision")[["v2_max", "nodes"]].max()
        )
        v = d.dropna()
        print(
            "accepted",
            len(v),
            v.portable.mean(),
            v.stock.mean(),
            v.portable_bad.sum(),
            v.stock_bad.sum(),
            v.nodes.sum(),
        )
    for s in ["0211", "1447", "public.tifxyz"]:
        z = read("inputs/" + s)
        out, k, rows = repair(z)
        print(s, len(rows), k.sum(), [r for r in rows if r[-1] != "border"][:4])
        pd.DataFrame(rows, columns="component top left nodes decision".split()).to_csv(
            "natural-" + s + ".csv", index=False
        )


if __name__ == "__main__":
    audit()
