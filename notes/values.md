[Research notes](../NOTES.md) / [Overwrite experiment](../lab/README.md)

# Why the largest attention weight lost

The question is “What’s the latest value of key 3?” The last four writes all use that key. The correct answer is 7.

In the first history the writes are `1, 10, 15, 7`. In the second they are `1, 1, 1, 7`. The last value gets the largest share of attention among the values in both histories. The answer flips from 7 to 1.

## Account for the difference

In this model the final head feeds a linear classifier directly. That makes it possible to account for the entire gap between the two output scores. A positive contribution favors 7 over 1. A negative one favors 1.

| Slot | Value before → after | Attention before → after | Contribution before | Contribution after |
| --- | --- | --- | ---: | ---: |
| 5 | 1 → 1 | 6.62% → 6.85% | −1.062 | −1.098 |
| 6 | 10 → 1 | 16.43% → 15.71% | +0.187 | −2.522 |
| 7 | 15 → 1 | 32.83% → 30.88% | −2.880 | −4.963 |
| 8 | 7 → 7 | 44.10% → 46.54% | +6.996 | +7.345 |
| **Full margin** | | | **+3.241** | **−1.239** |

In the second history the three old values contribute **−8.584** between them. The correction contributes **+7.345**. The remaining 13 positions together move the result by less than 0.001 in either run.

Slot 6 is particularly revealing. Its attention weight barely moves. Its contribution changes sign.

<details>
<summary>Where the numbers come from</summary>

Let $a_i$ be the final query’s attention weight on position $i$, $v_i$ the contextual value vector there and $u_j$ column $j$ of the output matrix. The difference in logits is

$$
z_7 - z_1 = \sum_{i=1}^{17} a_i \langle v_i, u_7-u_1 \rangle.
$$

A weight by itself has no sign information about the inner product. The table rounds the four largest contributions. The full margin uses every position. In a 16-class model this two-class margin alone cannot rule out a third winner. The actual predictions use all 16 logits.

[All 34 token records](../lab/results/trace.csv) · [Decomposition code](../lab/trace_pair.py) · [Run the example](../lab/experiments.ipynb)

</details>

## Separate the weights from what they carry

One example can be misleading. Across the full paired test, the mean weight on the latest value barely changed, from 49.24% to 49.31%. A mean could still conceal large changes on individual examples.

For each pair, run both histories through the same trained model. Save the last head’s attention row and its matrix of value vectors. Recombine the two rows with the two matrices and apply the original classifier.

| Attention row from | Vectors from distinct history | Vectors from repeated history |
| --- | ---: | ---: |
| Distinct history | 98.40% | 41.46% |
| Repeated history | 97.82% | 41.34% |

Start at the bottom right. Restoring the weights alone rescued a net **13** correct answers out of 10,240. Restoring the vectors alone rescued a net **5,784**.

Most of the loss in this final computation follows the value vectors. Those vectors already include the first layer’s work. The swap leaves open how the first layer produced them, and the hybrid activations may never occur in an ordinary forward pass.

[Swap results](../lab/results/patches.csv) · [Methods](../lab/METHODS.md) · [Next note on positional bias](recency.md)
