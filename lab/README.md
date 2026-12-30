[Taimoor Khan](https://github.com/TaimoorKhan10)  /  **Lab** · [Notes](../NOTES.md) · [Bookshelf](../BOOKSHELF.md) · [Internet finds](../FINDS.md)

# What the camera missed

Three experiments in computer vision. Make a call before opening each answer.

[Change the settings in Colab](https://colab.research.google.com/github/TaimoorKhan10/TaimoorKhan10/blob/main/lab/experiments.ipynb) · [View the notebook](experiments.ipynb)

## Where did number 7 go?

Two teammates run from left to right. The feed cuts out. When the picture returns, you can see both players but you can’t read their shirts. The dots mark their positions.

![Number 7 starts above 11. The two paths converge, disappear behind a gap and separate toward A above and B below.](pitch.svg)

**Which player is number 7 now?**

<details>
<summary><b>A · The player at the top</b></summary>

That works if both players bend their runs. The gold line follows number 7.

![Both players curve back toward their original sides.](cut.svg)

A tracker that pairs each player with the closest position after the gap would choose this version. Try B as well.

</details>

<details>
<summary><b>B · The player at the bottom</b></summary>

That works if both players keep their heading. Their paths cross. They can pass through the intersection at slightly different times.

![Number 7 keeps the same heading and reaches B.](cross.svg)

A tracker that extends the incoming lines would choose this version. Every visible dot is also consistent with A.

</details>

<details>
<summary><b>What would settle it?</b></summary>

A single clear frame of a shirt number after the gap. A sharper estimate of the two positions alone still leaves two possible assignments.

In a tracking test, try scoring location and identity separately. A system can locate both players perfectly and credit the wrong teammate with the assist.

[Work through the two matching rules](../notes/identity.md)

</details>

## Which way is the wheel turning?

A camera takes ten pictures a second. There’s one orange mark on a wheel turning at a constant speed. Assume a very short exposure.

![The mark moves from twelve o’clock to half past ten, nine, half past seven and six over five frames.](film.svg)

**Could the wheel be turning clockwise?**

<details>
<summary><b>Compare the two wheels</b></summary>

Yes. The left wheel moves 45° counterclockwise per frame. The right one moves 315° clockwise. Watch the marks when the middle light is brightest. Playback is slowed down ten times.

![The left wheel turns counterclockwise once while the right makes seven clockwise turns. The marks line up at every sample.](rotors.svg)

A camera only sees the angle left over after complete turns. At ten frames per second, −1.25 and +8.75 turns per second give exactly the same pictures. This is **temporal aliasing**.

Take one extra picture at 50 ms. Now the marks are 180° apart. One well-timed observation separates the two explanations.

</details>

## Pass or shoot?

A coach sends two different instructions. Each image is 132 × 44 pixels, shown enlarged and stretched horizontally so the texture is easy to see. Look for the letters in the horizontal stripes.

![Two black and white patterns. Horizontal stripes spell PASS in A and SHOOT in B.](signals.svg)

The camera makes a thumbnail by averaging each non-overlapping 4 × 4 square into one pixel. The grid starts in the top left corner.

**Could a model tell the two thumbnails apart?**

<details>
<summary><b>See exactly what reaches the model</b></summary>

![Two identical uniform gray thumbnails.](pooled.svg)

Each square has eight white pixels and eight black ones. Turning the stripes through 90° changes the letter but preserves the average. All 363 output pixels have the same value in both images.

No classifier given only those thumbnails can distinguish the two inputs. With equally likely instructions, the best possible accuracy over a balanced set is 50%. Change the block size to 2 in the [notebook](experiments.ipynb) and the letters return.

**Try moving the grid instead.** Keep the 4 × 4 blocks, shift the grid one pixel diagonally and wrap the edges. Now **154 of 363** pixels differ. The only thing that changed was where the first block started.

</details>

---

[Rebuild the diagrams](plates.py) with `python lab/plates.py` from the repository root. The figures use synthetic data and the Python standard library. [Check the arithmetic](test_plates.py) with `python -m unittest discover -s lab`. The optional notebook uses NumPy and Matplotlib. Running it in Colab may require a Google account.

[More things to play with](../FINDS.md)
