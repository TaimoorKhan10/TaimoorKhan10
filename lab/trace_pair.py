"""Decompose a single prediction into contributions from all 17 positions."""
from pathlib import Path
import sys
import numpy as np

from experiment import batch, save
from model import N, SLOTS, forward, train


def explain(p, last=7, count=3, row=0):
    """Zero-based last slot. Compare the latest label against the first old one."""
    if not 1 <= count <= last < SLOTS:
        raise ValueError('need at least one earlier slot and a valid last slot')
    prev = tuple(range(last-count, last))
    for kind in ('distinct', 'copies'):
        x = batch(last, prev, kind == 'copies')[row]
        right = x[2*last+1] - N
        old = x[2*prev[0]+1] - N
        z, (_, second, _) = forward(p, x[None])
        a, v = second[5][0, 0], second[4][0]
        parts = a * (v @ (p['U'][:, right] - p['U'][:, old]))
        gap = z[0, right] - z[0, old]
        np.testing.assert_allclose(parts.sum(), gap, atol=2e-5, rtol=1e-5)
        for i, token in enumerate(x):
            yield dict(case=kind, position=i+1, slot=i//2+1 if i < 2*SLOTS else 'query',
                       token=f'V{token-N}' if token >= N else f'K{token}',
                       attention=round(float(a[i]), 6), contribution=round(float(parts[i]), 6),
                       margin=round(float(gap), 6), current=int(right), old=int(old),
                       prediction=int(z.argmax()))


if __name__ == '__main__':
    model, _ = train(0, 'update')
    save(Path(sys.argv[1]), explain(model))
