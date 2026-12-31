[Research notes](../NOTES.md) / [Overwrite experiment](../lab/README.md)

# When the oldest record is still correct

There’s a cheap way to get the [repeated-write test](../lab/README.md) from **41.34% to 99.76%**. Take a trained model and double the variation in its learned preference for different positions. No gradient steps.

Before accepting the change, ask for the first entry in a dictionary where every key appears exactly once.

![For a single unambiguous write in slot one, accuracy drops from 100% to 34.8%. In slots five through eight, accuracy stays at 100%.](../lab/cost.svg)

Of 2,048 questions about that first entry, the modified models got only 712 right. The entry was old. It had never been superseded.

## Change one vector

The last query attends to 17 positions. Each attention score includes a learned scalar for the relative distance to that token. Eight distances correspond to values. Leave all other distances, the first layer and the classifier untouched.

For those eight numbers, subtract their mean, multiply by a factor, then add the mean back. This preserves the average bias across value positions. It can still change the total attention paid to values because softmax is nonlinear.

| Factor | One write | One overwrite | Three identical old values |
| --- | ---: | ---: | ---: |
| −1 · reflect around mean | 99.30% | 5.72% | 0.00% |
| 0 · flatten | 100% | 36.44% | 0.08% |
| 1 · learned | 100% | 99.96% | 41.34% |
| 2 · double | 88.99% | 99.29% | 99.76% |

Flattening preserves every ordinary lookup in this sample while almost eliminating correct answers on the repeated histories. Doubling produces an appealing overall score on conflicts, but the first two slots bear most of the cost on ordinary lookups.

For a memory evaluation, keep two separate cases at the same age. In one, an old record is the only valid answer. In the other, a later record replaces it. A policy that always discounts older information should have to pass both.

[Intervention code](../lab/experiment.py) · [Learned biases](../lab/results/biases.csv) · [Counts by position](../lab/results/trials.csv)
