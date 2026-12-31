[Lab](README.md) / Methods

# Reproducing the overwrite experiment

The only runtime dependency is NumPy. The reference runs used Python 3.12.16, NumPy 2.3.5, CPU and one BLAS thread. With a local checkout, start at the repository root.

```sh
cd lab
python -m venv .venv
. .venv/bin/activate
python -m pip install numpy==2.3.5
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -m unittest -v test_study
python experiment.py smoke --quick
```

The quick run trains four models with seed 0. For all 32 models and the worked example, use fresh output paths.

```sh
python experiment.py my-run
python trace_pair.py my-run/trace.csv
diff -qr results my-run
```

The trace script retrains the seed-0 single-overwrite model. Minor numerical differences across BLAS implementations can compound during training. Compare trends across seeds if files differ. The [notebook](experiments.ipynb) includes the model and a one-seed probe. It needs no checkout. To redraw the article figures from the checked-in CSVs, run `python figures.py`.

## Model

[model.py](model.py) implements the forward pass, gradients and Adam. Each input interleaves eight keys and eight values, then appends the queried key. Keys and values have disjoint 16-token vocabularies. The target is the value at the last occurrence of that key before the query.

Two causal, single-head attention layers have width 32. The first writes into the residual stream. The second computes only the final query row and feeds its weighted sum directly into a 16-way linear readout. There is no second residual, MLP, normalization or dropout. Each layer adds one learned scalar per relative distance before softmax.

| Parameters | Count |
| --- | ---: |
| Token embeddings | 1,024 |
| Two sets of query, key and value projections | 6,144 |
| Two distance tables | 34 |
| Readout | 512 |
| **Total** | **7,714** |

Each run uses 1,200 Adam steps, 64 fresh examples per step, cross-entropy, learning rate 0.006, betas 0.9 and 0.999, epsilon 1e−8. Weights use seed 0 through 7. Data use 1,000 plus that seed. All conditions use the same random draws within a seed. Scores use the final checkpoint.

## Training distributions

Start with eight distinct keys and eight distinct values sampled independently without replacement. Select two different slots uniformly without replacement. For ordinary lookups, query the first slot drawn. For the matched 25% subset, the following rules apply.

| CSV label | Query and changes on that subset |
| --- | --- |
| `unique` | Still query the first slot drawn. |
| `position` | Query the later of the two slots. Leave the keys distinct. |
| `update` | Query the later slot. Give the earlier slot its key, retaining the earlier value. |
| `repeat` | As in `update`, then copy that stale binding into 0, 1 or 2 additional random slots before the answer, capped by availability. |

The last three conditions match on the query, answer and answer position. The last two differ in the number of overwritten records and the diversity of distractors. This comparison cannot isolate the effect of multiplicity from every change to the training distribution.

## Evaluation and raw files

[experiment.py](experiment.py) generates 256 fresh background dictionaries per answer slot using seed `42000 + zero_based_slot`. All models and relevant variants share those backgrounds. CSV positions start at 1. Each accuracy is the sum of correct predictions divided by the sum of trials in the selected rows. The same histories recur across seeds, so 10,240 model predictions represent 1,280 paired histories per condition. Seed ranges are descriptive.

- [trials.csv](results/trials.csv) contains all eight single positions, all 28 ordered-in-time pairs, runs of two or three preceding writes for answer slots 4–8, and all 35 three-write placements before slot 8. Select `factor=1` for unmodified models. For the main comparison, select `distinct` or `copies` with three hyphen-separated positions in `previous`. Exclude `geometry`, which overlaps those tests. Other factors change the [distance bias](../notes/recency.md).
- [stress.csv](results/stress.csv) fixes slot 8 and sweeps one to seven adjacent copies. The control changes their key together, holding values fixed. At seven copies no unrelated slots remain in the target condition. Accuracy there alone does not establish a general overwrite algorithm.
- [patches.csv](results/patches.csv) crosses the entire second-layer attention row with the entire contextual value matrix from the matched histories. The two unmodified combinations must reconstruct their original predictions exactly.
- [biases.csv](results/biases.csv) lists the loss on the final training batch, the first layer’s peak bias distance and the second layer’s value-position biases in sequence order.
- [trace.csv](results/trace.csv) records both histories in the [worked example](../notes/values.md). Use seed 0, `update`, slot 8, three older writes, row 0, factor 1.

In the trial and stress tables, `stale` counts predictions matching any designated earlier value, even in the other-key control. Attention masses refer to value-token positions only. The full attention row also contains keys and the query.

## Scope and references

This is an exploratory synthetic study. Training histories contain at most one overwrite with a different value. The three-distinct-old-values condition is outside all four training distributions. The fixed length and the small vocabulary allow shortcuts tied to position. There is no evaluation of natural language, longer contexts or pretrained systems.

The design draws on [associative recall](https://arxiv.org/abs/2312.04927), [attention circuits](https://transformer-circuits.pub/2021/framework/index.html) and [activation patching](https://arxiv.org/abs/2404.15255). The task here uses one query and explicit last-write semantics. Code and write-up were developed with AI assistance. All reported measurements come from the linked runs.
