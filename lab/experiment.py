"""Reproduce the overwrite study. Run from this directory with Python 3.10+."""
import argparse
import csv
from itertools import combinations
from pathlib import Path

import numpy as np

from model import MODES, N, SLOTS, forward, sample, train

SEEDS = range(8)
PER_SLOT = 256


def batch(last, earlier=(), copies=True):
    """Same background dictionary across experiments for each last-write slot."""
    x, _ = sample(np.random.default_rng(42000 + last), PER_SLOT, 'unique')
    x[:, -1] = x[:, 2*last]
    for i in earlier:
        x[:, 2*i] = x[:, -1]
        if copies:
            x[:, 2*i+1] = x[:, 2*earlier[0]+1]
    return x


def probe(count, control):
    last = SLOTS - 1
    prev = tuple(range(last - count, last))
    x = batch(last, prev, True)
    if control:
        # Give all stale copies one unrelated key, leaving values unchanged.
        # Use the original distinct key from the first stale slot.
        other = batch(last)[:, 2*prev[0]]
        for i in prev:
            x[:, 2*i] = other
    return x, prev


def stress(p, seed, mode):
    for n in range(1, SLOTS):
        for control in (False, True):
            x, prev = probe(n, control)
            yield dict(seed=seed, training=mode, copies=n,
                       key='other' if control else 'target',
                       **evaluate(p, x, SLOTS-1, prev))


def conditions():
    for last in range(SLOTS):
        yield 'single', (), last, batch(last)
        for first in range(last):
            yield 'pair', (first,), last, batch(last, (first,))
        if last < 3:
            continue
        for n in [2, 3]:
            prev = tuple(range(last-n, last))
            for copies in (True, False):
                yield 'copies' if copies else 'distinct', prev, last, batch(last, prev, copies)
    for prev in combinations(range(SLOTS-1), 3):
        yield 'geometry', prev, SLOTS-1, batch(SLOTS-1, prev)


def adjust(p, factor):
    """Rescale the centered second-layer value-position bias only."""
    if factor == 1:
        return p
    b = p['b2'].copy()
    slots = b[1::2]
    slots[:] = slots.mean() + factor*(slots - slots.mean())
    return {**p, 'b2': b}


def evaluate(p, x, last, earlier):
    logits, (_, second, _) = forward(p, x)
    a = second[5][:, 0, 1::2]
    values = x[:, 1::2] - N
    predicted = logits.argmax(1)
    correct = predicted == values[:, last]
    stale = (predicted[:, None] == values[:, earlier]).any(axis=1)
    return dict(total=len(x), correct=int(correct.sum()), stale=int(stale.sum()),
                latest_mass=round(float(a[:, last].mean()), 6),
                stale_mass=round(float(a[:, earlier].sum(axis=1).mean()), 6))


def evaluate_all(p, seed, mode):
    for case, prev, last, x in conditions():
        # Test interventions on the same rows for exact before/after comparisons.
        factors = [1] if case == 'geometry' else [1, 0, -1, 2]
        for factor in factors:
            scores = evaluate(adjust(p, factor), x, last, prev)
            yield dict(seed=seed, training=mode, case=case, factor=factor,
                       previous='-'.join(str(i+1) for i in prev), latest=last+1, **scores)


def measures(p, history, seed, mode):
    return dict(seed=seed, training=mode, batch_loss=round(history[-1],8),
                first_peak=int(p['b1'].argmax()),
                **{f'slot_{i+1}': round(float(v),6)
                   for i,v in enumerate(p['b2'][1::2][::-1])})


def routes(p, x):
    scores, (_, second, _) = forward(p, x)
    weights, values = second[5], second[4]
    return weights, values, scores.argmax(1)


def patch(p, seed, mode):
    """Swap the final attention weights and value vectors on paired inputs."""
    for last in range(3, SLOTS):
        earlier = tuple(range(last - 3, last))
        inputs = {kind: batch(last, earlier, kind == 'copies')
                  for kind in ('distinct', 'copies')}
        parts = {kind: routes(p, x) for kind, x in inputs.items()}
        answer = inputs['copies'][:, 2*last+1] - N
        for source_a, (a, _, original) in parts.items():
            for source_v, (_, v, _) in parts.items():
                prediction = ((a @ v)[:, 0] @ p['U']).argmax(1)
                if source_a == source_v:
                    np.testing.assert_array_equal(prediction, original)
                yield dict(seed=seed, training=mode, latest=last+1,
                           weights=source_a, values=source_v, total=len(answer),
                           correct=int((prediction == answer).sum()))


def save(path, records):
    rows = iter(records)
    first = next(rows)
    with path.open('x', encoding='utf-8', newline='') as file:
        writer = csv.DictWriter(file, fieldnames=list(first), lineterminator='\n')
        writer.writeheader()
        writer.writerow(first)
        writer.writerows(rows)


def study(out, seeds, fit=train):
    out.mkdir(parents=True, exist_ok=False)
    biases, interventions, sweep = [], [], []

    def trials():
        for seed in seeds:
            for mode in MODES:
                print(f"seed={seed} training={mode}", flush=True)
                p, history = fit(seed, mode)
                biases.append(measures(p, history, seed, mode))
                interventions.extend(patch(p, seed, mode))
                sweep.extend(stress(p, seed, mode))
                yield from evaluate_all(p, seed, mode)
    save(out / 'trials.csv', trials())
    save(out / 'biases.csv', biases)
    save(out / 'patches.csv', interventions)
    save(out / 'stress.csv', sweep)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out', type=Path, help='new directory for CSV files')
    parser.add_argument('--quick', action='store_true', help='only the first seed')
    args = parser.parse_args()
    study(args.out, [0] if args.quick else SEEDS)
