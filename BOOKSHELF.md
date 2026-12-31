[Taimoor Khan](https://github.com/TaimoorKhan10)  /  [Lab](lab/README.md) · [Research notes](NOTES.md) · **Bookshelf** · [The Index](FINDS.md)

# Bookshelf

Six books in three pairs. Each pair comes with something to try.

![Reading pairs. Fitzpatrick and Waldrop, Shiffman and MacKay, Szeliski and Tufte.](shelf.svg)

## A week and a lifetime

[**The Mom Test**](https://www.momtestbook.com/) · Rob Fitzpatrick<br>
[**The Dream Machine**](https://stripe.press/book/the-dream-machine) · M. Mitchell Waldrop

Ask somebody about a problem they had last Thursday. Then think about J. C. R. Licklider trying to imagine a world where people could interact directly with computers.

There’s a useful tension here for a founder. People can describe yesterday’s frustrations in extraordinary detail. How much of tomorrow’s product should you expect them to imagine?

**Try it.** Pick a tool you use every day. Write down the last thing you did with it. Now describe the same task to someone who has never seen the tool, without naming any of its features.

## A coin and a pencil

[**The Nature of Code**](https://natureofcode.com/) · Daniel Shiffman · Read online<br>
[**Information Theory, Inference, and Learning Algorithms**](https://www.inference.org.uk/itprnn/book.html) · David J. C. MacKay · Free PDF on the author’s site

Start with Shiffman’s random walks. Then take MacKay’s question of how much information a message carries and apply it to the walk itself.

Flip a fair coin ten times. Move one step left for heads and one right for tails. You finish where you started.

**How many different walks could have brought you home?**

<details>
<summary>Count the paths</summary>

There are 1,024 possible walks. To finish at home, exactly five of the ten steps must go left. There are 252 ways to choose those five positions.

Even with the endpoint known exactly, naming the path still takes about eight bits of information on average. The arithmetic is `log₂(252) ≈ 7.98` because all 252 return paths are equally likely.

</details>

## The missing pixels

[**Computer Vision: Algorithms and Applications**](https://szeliski.org/Book/) · Richard Szeliski<br>
[**The Visual Display of Quantitative Information**](https://www.edwardtufte.com/book/the-visual-display-of-quantitative-information/) · Edward R. Tufte

Film a hand passing in front of a patterned wall. Pause on two consecutive frames. A strip of wall has just come into view. Where was that strip in the first frame?

Read Szeliski on optical flow, then look at the dense field of arrows a flow estimator produces. An arrow can look perfectly convincing even where the earlier frame has no visible match.

**Try it.** Sketch the backward flow twice. In the second drawing, leave the newly visible strip blank and give the blank space a key. Which version would you trust to explain a tracking error?
