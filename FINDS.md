[Taimoor Khan](https://github.com/TaimoorKhan10)  /  [Lab](lab/README.md) · [Research notes](NOTES.md) · [Bookshelf](BOOKSHELF.md) · **The Index**

# The Index

## What counts as remembering?

[**Zoology**](https://arxiv.org/abs/2312.04927) · Arora et al.<br>
Start at multi-query associative recall. A dictionary fits in the input. How many bindings have to survive until the questions arrive? The [overwrite experiment](lab/README.md) goes in a different direction. It asks one question and lets the same key change meaning.

[**Lost in the Middle**](https://arxiv.org/abs/2307.03172) · Liu et al.<br>
Find the plot that moves the relevant document through a fixed context. Imagine an evaluation set where the author always appends the evidence last. Which part of that curve would make it into the report?

[**RULER**](https://arxiv.org/abs/2404.06654) · Hsieh et al.<br>
Compare retrieving several values for one key with following a chain of variable assignments. Both can fit in the same context window. Only one requires the first lookup to tell you what to look up next.

## What did a head contribute?

[**A Mathematical Framework for Transformer Circuits**](https://transformer-circuits.pub/2021/framework/index.html) · Elhage et al.<br>
Look for the QK and OV circuits. The first determines where information comes from. The second determines what the head writes. Try predicting which output token will gain from a large attention weight using the QK circuit alone.

[**In-context Learning and Induction Heads**](https://transformer-circuits.pub/2022/in-context-learning-and-induction-heads/index.html) · Olsson et al.<br>
Trace the pattern `A B … A → B`. The token matching the current one and the token worth copying are one position apart. Follow the role of the previous-token head in closing that gap.

[**How to use and interpret activation patching**](https://arxiv.org/abs/2404.15255) · Heimersheim & Nanda<br>
Read the discussion of denoising and noising before looking at [the four swaps](notes/values.md). Restoring an answer in a failing run and destroying it in a working run ask different questions.

## Which information survives compression?

[**ColBERT**](https://arxiv.org/abs/2004.12832) · Khattab & Zaharia<br>
Work through MaxSim for a two-token query. Each query token gets its own best match in a passage. Duplicate one passage vector ten times. The maximum stays fixed. Compare that with the effect of repeated values in a [weighted sum](notes/values.md).

[**SAM 2**](https://arxiv.org/abs/2408.00714) · Ravi et al.<br>
Follow a user correction through the memory encoder and into a later frame. Check which prompted frames remain available when recent unprompted frames have already left the memory bank.

## Where does inference time go?

[**FlashAttention**](https://arxiv.org/abs/2205.14135) · Dao et al.<br>
Find the running maximum and normalizer in the tiled softmax. They explain how the kernel can move on to the next block without writing the entire attention matrix to GPU memory.

[**PagedAttention**](https://arxiv.org/abs/2309.06180) · Kwon et al.<br>
Follow two continuations of one prompt. Mark which key/value blocks can be shared and the first block that needs a private copy. The partially filled last block is the interesting one.

[**Fast Inference from Transformers via Speculative Decoding**](https://arxiv.org/abs/2211.17192) · Leviathan et al.<br>
Stop at the first rejected draft token. Sampling straight from the target distribution here is tempting. Write out a two-token vocabulary and check why the algorithm samples from a residual distribution instead.

<details>
<summary>Work through one rejection</summary>

Suppose the draft model gives A a probability of 0.8 and B a probability of 0.2. The target wants 0.5 for each.

Accept an A with probability 0.5 / 0.8 and accept every B. The accepted drafts already provide 0.5 of the total mass for A and 0.2 for B. All 0.3 of the rejected mass must go to B. Drawing again from the target would give A an extra 0.15 and produce a biased 65/35 split.

</details>
