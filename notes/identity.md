[Notes](../NOTES.md) / Computer vision

# Who gets the assist?

Number 7 and number 11 disappear during a gap in the broadcast. A moment later, the player at the bottom of the frame sets up a goal.

![Two tracks approaching a gap, then two tracks separating.](../lab/pitch.svg)

Who gets the assist? Here are two ways to write the matching rule. Both use the same observations.

## Stay close to the last sighting

Take the drawing’s vertical coordinate, increasing down the page. Just before the gap, number 7 is at 138 and number 11 is at 222. When the feed resumes, the upper player A is at 138 and the lower player B is at 222.

Pairing each player with the nearest vertical position gives a total displacement of zero. Swapping the assignments costs 84 + 84 = 168. This rule gives the assist to **11**.

![Both players bend their runs, keeping their original order.](../lab/cut.svg)

## Keep going in the same direction

The incoming tracks cover 280 horizontal units. Over that distance, number 7 moves 84 units down and number 11 moves 84 units up. The gap is also 280 units wide.

Continue those slopes through the gap. Number 7 now lands at 138 + 84 = 222 and number 11 at 222 − 84 = 138. Matching to these predictions gives the assist to **7**.

![Both players continue along their previous headings and switch order.](../lab/cross.svg)

The disagreement comes from the reference point. Both rules minimize distance. One measures from the last observation and the other measures from a forecast.

## A test for the tracker

Keep a copy of the video with readable shirts. Hide the middle of the play from the tracker and use the original to check its answer. Repeat with a play where the players turn back. A tracker that always assumes a crossing should fail the second test.

Measure two things separately.

- **Location.** Can you match the predicted positions to the two actual positions in each visible frame, ignoring the shirt numbers?
- **Identity.** At the first readable frame after the gap, how many players still have the right number?

In this example the wrong assignment gets two out of two on location and zero out of two on identity. The cost of that mistake depends on who’s using the video. A coach checking the spacing between the players still gets the right distance. The person recording assists gets the wrong name.

[Try the other two experiments](../lab/README.md)
