"""Local consistency with the July mesh, specific to the Paris4 June stripes."""
import numpy as np
from donor import inv, tree


def inside(q, uv, valid):
    return valid.all(1) & ((uv >= 0) & (uv < np.array(q.shape[:2]) - 1)).all((1, 2))


def check(q, index, rim, proposal):
    """Return cumulative rim and path masks. Never alter the proposal."""
    kd, positions = index
    uv, res, valid = inv(q, rim, positions[kd.query(rim)[1]])
    norm = np.linalg.norm
    span = uv[:, 2] - uv[:, 1]
    edges = (
        inside(q, uv, valid)
        & (norm(res, axis=2).max(1) < 8)
        & (norm(span - [0, 9], axis=1) < 1.5)
        & (norm(res[:, 2] - res[:, 1], axis=1) < 3)
    )
    passed = np.zeros(len(edges), bool)
    if edges.any():
        anchors = uv[edges, 1:3]
        seed = anchors[:, :1] + span[edges, None] * (np.arange(1, 9)[:, None] / 9)
        path, offset, good = inv(q, proposal[edges], seed)
        cols = np.c_[anchors[:, 0, 1], path[:, :, 1], anchors[:, 1, 1]]
        passed[edges] = (
            inside(q, path, good)
            & (norm(offset, axis=2).max(1) < 2.5)
            & (norm(path - seed, axis=2).max(1) < 1)
            & (np.diff(cols, axis=1) > 0).all(1)
        )
    return edges, passed


def verify(q, p, y, x, proposal, eligible, index=None):
    if index is None:
        index = tree(q)
    edges = np.zeros(len(y), bool)
    path = edges.copy()
    ids = np.flatnonzero(eligible)
    for i in range(0, len(ids), 4096):
        s = ids[i:i + 4096]
        rim = p[y[s, None], x[s, None] + [-1, 0, 9, 10]]
        edges[s], path[s] = check(q, index, rim, proposal[s])
    return edges, path
