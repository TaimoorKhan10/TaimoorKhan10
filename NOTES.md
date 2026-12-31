[Taimoor Khan](https://github.com/TaimoorKhan10)  /  [Lab](lab/README.md) · **Research notes** · [Bookshelf](BOOKSHELF.md) · [The Index](FINDS.md)

# Research notes

## Model internals

[**Why the largest attention weight lost**](notes/values.md)<br>
One wrong prediction, accounted for token by token. Swapping the final layer’s weights and value vectors separately puts the explanation to a test.

[**When the oldest record is still correct**](notes/recency.md)<br>
Doubling a learned distance bias almost fixes the overwrite test. It also breaks a much easier lookup at the start of the sequence.

## Evaluation

[**When a search result disappears and every score stays flat**](experiments/search-evidence.md)<br>
A two-letter country code disappears from a BM25 index. Recall, reciprocal rank and nDCG all miss the change. A two-document reproduction.

[**How to evaluate a coding agent**](SYSTEMS.md)<br>
Six experiments covering file selection, tool use and recovery. Each one specifies what to hold fixed and which evidence to save.
