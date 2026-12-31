[Taimoor Khan](https://github.com/TaimoorKhan10)  /  **Lab** · [Research notes](../NOTES.md) · [Bookshelf](../BOOKSHELF.md) · [The Index](../FINDS.md)

# When a stale value outvotes its correction

[Run in Colab](https://colab.research.google.com/github/TaimoorKhan10/TaimoorKhan10/blob/main/lab/experiments.ipynb) · [View notebook](experiments.ipynb) · [Methods](METHODS.md) · [Results](results)

Give a model eight key–value pairs. Ask for the most recent value of one key. Here are two runs of the same model, with the four unrelated entries left out.

| Earlier writes to key 3 | Last write | Model’s answer |
| --- | --- | --- |
| 1, 10, 15 | 7 | **7** |
| 1, 1, 1 | 7 | **1** |

Only two tokens changed. The surprising part is that the model put *more* attention on the correction in the second run. Its weight rose from 44.1% to 46.5%. [Follow the prediction through the last layer →](../notes/values.md)

## How often does it happen?

Eight small attention models learned to answer ordinary lookups and to handle a single overwrite. At test time, each model saw the same 1,280 pairs of histories. Each pair kept the keys, the question, the positions and the answer fixed.

With three different old values, accuracy was **98.4%**. With three copies of one old value, it fell to **41.3%**. Of the 6,007 mistakes on the repeated histories, 6,006 returned the obsolete value.

All eight seeds lost accuracy. The best seed on repeated histories scored 53.8%. The worst seed on distinct histories still scored 94.5%.

## What if the model sees repetition during training?

The next test keeps the correction in slot eight and varies the number of identical writes immediately before it. The second group of models trained with up to three copies of an old value. Both groups saw the same number of examples.

![At one old write both groups exceed 97% accuracy. At seven, the single-overwrite group scores 1.0% and the group trained with copies scores 93.7%.](stress.svg)

Why does the red line read 43.9% at three copies? The chart fixes the answer at the end. The 41.3% above averages over five possible answer positions.

**A control.** Give the repeated writes a different key and keep every value in place. The single-overwrite models scored 100% at all seven repetition counts. Repetition alone was harmless in this test.

**Spacing matters too.** With the correction still in slot eight, three identical writes in slots 1, 2 and 3 gave 97.8% accuracy. Moving the repeated pattern to slots 5, 6 and 7 gave 43.9%. The [placement sweep](results/trials.csv) covers all 35 triples. Different triples can also change which old value is repeated.

## What did the extra training cost?

| Training data | One write | One overwrite | Three different old values | Three identical old values |
| --- | ---: | ---: | ---: | ---: |
| Unique keys | 99.92% | 26.63% | 27.26% | 13.82% |
| Unique keys, matched answer positions | 100% | 27.26% | 29.60% | 9.20% |
| Single overwrites included | 100% | 99.96% | **98.40%** | 41.34% |
| Repeated writes included | 99.82% | 98.34% | 91.71% | **96.71%** |

The second row controls for how often the correct answer appears late. Matching that frequency barely helped with one overwrite. Training on repeated writes helped substantially with copies, but accuracy on three *different* old values fell by 6.69 points.

One tempting shortcut is to bias the model toward newer records after training. [That works until you need an old record that is still correct.](../notes/recency.md)

## A test worth keeping

For a system that stores revisions, try three histories side by side. Repeat an obsolete value, vary the obsolete values, then assign the repeats to a different key. Keep the final answer fixed. Record which wrong answer comes back. That last check distinguishes a stale read from an unrelated error.

These results come from 32 purpose-trained, 7,714-parameter models on synthetic sequences of 17 tokens. They say nothing directly about the failure rate of a deployed assistant. The [methods and code](METHODS.md) give the exact training distributions, interventions and limits.
