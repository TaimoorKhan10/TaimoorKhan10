# When a search result disappears and every score stays flat

An assistant searches for `UK API`. It used to get the UK guide first. Now it gets the global guide. The request is identical and the retrieval dashboard still looks healthy.

I reproduced this with two synthetic documents and one change to a BM25 index. Raising the minimum token length from two to three removes `UK` from both the query and the documents. The documents tie on the remaining terms. This implementation keeps insertion order for ties, so the global guide wins.

| Check at rank 1 | Before | After |
| --- | --- | --- |
| First document | UK guide | Global guide |
| Recall | 0.5 | 0.5 |
| Reciprocal rank | 1 | 1 |
| nDCG | 1 | 1 |

The labels mark both guides relevant. Each ranking retrieves one of the two at the first position. The scores are correct for those labels. The application needs a more specific test.

## Reproduce it

Use a new directory, a POSIX shell and Python 3.10+. Only the two checkouts require network access. The experiment uses the standard library and the checked-out code.

```bash
git clone https://github.com/TaimoorKhan10/replayd.git
git -C replayd checkout --detach daf713ff667fd3d870634f318438aac3bca02bf8
git clone https://github.com/TaimoorKhan10/Enterprise-RAG-Framework.git
git -C Enterprise-RAG-Framework checkout --detach 824f0442d4e6a7a0de6c2921c819a70d0a1ae9b9
PYTHONPATH="$PWD/replayd:$PWD/Enterprise-RAG-Framework" python -S - <<'PY'
import json
from replayd.diff import compare as diff, parse_trace
from src.evaluation.compare import compare, render
from src.retrieval.sparse.bm25_retriever import BM25Retriever

def run(min_length, query="UK API"):
    index = BM25Retriever({"min_token_length": min_length})
    index.add_documents([
        {"id": "global", "text": "API documentation"},
        {"id": "uk", "text": "UK API documentation"},
    ])
    ids = [hit["id"] for hit in index.search(query)]
    call = {"name": "search", "arguments": {"query": query}, "result": ids}
    return parse_trace(json.dumps({"tool_calls": [call]})), ids

before, old = run(2)
after, new = run(3)
print("Rankings:", old, "->", new)
assert not diff(before, after)["changes"]
assert diff(before, run(3, "API")[0])["changes"]  # control

pair = {"id": "docs", "relevant": ["global", "uk"], "before": old, "after": new}
report = compare([pair], k=1)
print(render(report))
assert report["regressions"] == 0
assert report["cases"][0]["lost"] == ["uk"]
assert compare([pair], k=2)["lost_pairs"] == 0
assert compare([dict(pair, relevant=["uk"])], k=1)["regressions"] == 1
PY
```

The last line should read `FLAT  docs  lost uk | gained global`.

## Which check belongs in CI?

- **Did the agent change its request?** The [tool diff](https://github.com/TaimoorKhan10/replayd/blob/daf713ff667fd3d870634f318438aac3bca02bf8/replayd/diff.py) compares names and arguments. Changing the query to `API` trips this check. Changing the search index alone leaves it quiet.
- **Did we lose a source?** At rank one, [the evidence check](https://github.com/TaimoorKhan10/Enterprise-RAG-Framework#catch-lost-evidence-in-ci) catches the swap. At rank two both sources are present again. Use the cutoff the application actually consumes.
- **Was the replacement acceptable?** If only the UK guide can answer this question, label only that guide relevant. The same change now takes recall at one from 1 to 0. If either guide is fine, blocking on every swap would reject acceptable changes.

This tests retrieval. To check the answer itself, add a separate assertion about the regional information the assistant must return.
