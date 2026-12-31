"""Offline checks. Run from lab/ with python -m unittest -v test_study."""
import csv
import unittest
from pathlib import Path

import numpy as np

from experiment import adjust, batch, evaluate, patch, probe
from model import MODES, N, SLOTS, forward, init, loss_grad, sample
from trace_pair import explain


class Inputs(unittest.TestCase):
    def test_targets_and_controls(self):
        samples = {mode: sample(np.random.default_rng(3), 1024, mode) for mode in MODES}
        for mode, (x, y) in samples.items():
            hits = x[:, :-1:2] == x[:, -1:]
            latest = SLOTS - 1 - hits[:, ::-1].argmax(1)
            np.testing.assert_array_equal(x[np.arange(len(x)), 2*latest+1] - N, y)
            self.assertEqual(hits.sum(1).max(), dict(unique=1, position=1,
                                                     update=2, repeat=4)[mode])
            if mode != 'unique':
                np.testing.assert_array_equal(y, samples['position'][1])
                np.testing.assert_array_equal(x[:, -1], samples['position'][0][:, -1])
        with self.assertRaises(ValueError):
            sample(np.random.default_rng(3), 1, 'typo')

    def test_paired_inputs(self):
        for end in range(3, SLOTS):
            prev = tuple(range(end-3, end))
            x, y = (batch(end, prev, c) for c in (False, True))
            np.testing.assert_array_equal(np.flatnonzero((x != y).any(0)),
                                          [2*end-3, 2*end-1])
            self.assertTrue(((x != y).sum(1) == 2).all())
            self.assertTrue((y[:, 2*end-5:2*end:2] == y[:, 2*end-5:2*end-4]).all())

    def test_unrelated_key_control(self):
        for n in range(1, SLOTS):
            x, slots = probe(n, False)
            y, _ = probe(n, True)
            np.testing.assert_array_equal(x[:, 1::2], y[:, 1::2])
            np.testing.assert_array_equal(x[:, -3:], y[:, -3:])
            self.assertTrue((x[:, 2*np.array(slots)] == x[:, -1:]).all())
            self.assertTrue((y[:, :-3:2] != y[:, -1:]).all())


class Model(unittest.TestCase):
    def test_gradients(self):
        x, y = sample(np.random.default_rng(13), 7, 'repeat')
        p = {k: v.astype('d') for k, v in init(5).items()}
        self.assertEqual(sum(v.size for v in p.values()), 7714)
        _, grad = loss_grad(p, x, y)
        eps = 1e-5
        for k, v in p.items():
            with self.subTest(k=k):
                i = np.unravel_index(np.abs(grad[k]).argmax(), v.shape)
                before = v[i]
                v[i] = before + eps
                plus, _ = loss_grad(p, x, y)
                v[i] = before - eps
                minus, _ = loss_grad(p, x, y)
                v[i] = before
                self.assertAlmostEqual(grad[k][i], (plus-minus)/(2*eps), places=7)

    def test_causal_mask(self):
        x = batch(4)[:3]
        _, (first, second, _) = forward(init(0), x)
        self.assertFalse(np.triu(first[5], 1).any())
        for layer in (first, second):
            np.testing.assert_allclose(layer[5].sum(-1), 1, atol=2e-7)

    def test_position_edit_only_changes_value_biases(self):
        p = init(0)
        p['b2'][:] = np.arange(len(p['b2']))
        flat = adjust(p, 0)
        np.testing.assert_array_equal(flat['b2'][::2], p['b2'][::2])
        self.assertTrue((flat['b2'][1::2] == 8).all())
        np.testing.assert_array_equal(p['b2'], np.arange(len(p['b2'])))
        np.testing.assert_array_equal(adjust(p, -1)['b2'][1::2], p['b2'][1::2][::-1])

    def test_patch_reconstructs_original(self):
        p = init(4)
        rows = list(patch(p, 4, 'update'))
        self.assertEqual(len(rows), 20)
        for r in rows:
            if r['weights'] == r['values']:
                end = r['latest'] - 1
                prev = tuple(range(end-3, end))
                x = batch(end, prev, r['values'] == 'copies')
                self.assertEqual(r['correct'], evaluate(p, x, end, prev)['correct'])

    def test_logit_accounting(self):
        for r in (0, 100, 255):
            self.assertEqual(len(list(explain(init(0), row=r))), 34)


class Report(unittest.TestCase):
    def test_published_counts(self):
        root = Path(__file__).parent / 'results'
        with (root / 'trials.csv').open(encoding='utf8') as file:
            data = list(csv.DictReader(file))
        self.assertEqual(len(data), 8288)
        for mode, case, factor, expected in [
            ('update', 'distinct', 1, 10076), ('update', 'copies', 1, 4233),
            ('repeat', 'copies', 1, 9903), ('update', 'copies', 2, 10215)
        ]:
            rows = [r for r in data if r['training'] == mode and r['case'] == case
                    and int(r['factor']) == factor and r['previous'].count('-') == 2]
            self.assertEqual(sum(int(r['total']) for r in rows), 10240)
            self.assertEqual(sum(int(r['correct']) for r in rows), expected)


if __name__ == '__main__':
    unittest.main()
