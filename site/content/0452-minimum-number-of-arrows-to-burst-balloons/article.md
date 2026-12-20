---
title: 452. Minimum Number of Arrows to Burst Balloons
cover: 00-cover.png
source: article.md
---

**Medium · Top Interview 150 · Greedy · Intervals**

![Cover: Minimum Number of Arrows to Burst Balloons](assets/00-cover.png)

The useful decision in this problem is where to place the next arrow. If the goal is to burst as many remaining balloons as possible with one shot, place that arrow at the earliest finishing point among them.

That choice gives the arrow the best chance of intersecting every interval that could still be covered. Sorting by balloon end positions makes the decision straightforward: keep the end of the last arrow, and shoot again only when the next balloon starts strictly after it.

## Problem statement

Each balloon is represented by an interval `[xStart, xEnd]` on a horizontal axis. An arrow shot at coordinate `x` bursts every balloon whose interval contains `x`, including either endpoint.

Return the minimum number of arrows required to burst all balloons.

For example:

```text
points = [[10,16], [2,8], [1,6], [7,12]]
output = 2
```

One arrow at coordinate `6` bursts `[1,6]` and `[2,8]`. A second arrow at coordinate `12` bursts `[7,12]` and `[10,16]`.

The important detail is that the intervals are closed. If an arrow is at `6`, a balloon starting at `6` is also burst. Therefore, a new arrow is needed only when `start > lastArrow`, not when `start >= lastArrow`.

The problem guarantees at least one balloon, so initializing the answer to one and reading `points[0]` is valid.

## Why sorting by start is not the useful decision

A first attempt might sort balloons by their starting coordinate and place an arrow at the start of each uncovered balloon. That does not maximize overlap. A balloon that starts early can extend far to the right, while another balloon may finish much sooner.

The right endpoint gives a stronger decision. Consider the first balloon after sorting by end. Any valid solution must place an arrow somewhere inside this balloon. Among all possible positions inside it, its right endpoint is the position that leaves the largest remaining portion of the number line available to intersect later balloons.

That is the greedy choice.

## Greedy strategy

Sort the intervals in ascending order of their end coordinate. Then:

1. Place the first arrow at the end of the first interval.
2. Keep that coordinate in `last`.
3. Scan the remaining intervals in sorted order.
4. If the next interval starts at or before `last`, the existing arrow bursts it.
5. If its start is greater than `last`, the existing arrow cannot reach it. Add an arrow at this interval's end and update `last`.

The state is deliberately small:

| Variable | Meaning |
|---|---|
| `arrows` | Number of arrows placed so far |
| `last` | Coordinate of the most recently placed arrow |
| `start` | Left endpoint of the interval currently being examined |
| `end` | Right endpoint of the current interval |

The arrow position does not need to be stored in a collection. Since intervals are sorted by end, every new arrow can be placed at the current interval's end.

## Walk through the example

Start with:

```text
[[10,16], [2,8], [1,6], [7,12]]
```

After sorting by end:

```text
[1,6], [2,8], [7,12], [10,16]
```

The scan proceeds as follows.

| Interval | Check | Decision | `arrows` | `last` |
|---|---|---|---:|---:|
| `[1,6]` | First interval | Shoot at 6 | 1 | 6 |
| `[2,8]` | `2 <= 6` | Reuse arrow at 6 | 1 | 6 |
| `[7,12]` | `7 > 6` | Shoot at 12 | 2 | 12 |
| `[10,16]` | `10 <= 12` | Reuse arrow at 12 | 2 | 12 |

![Animated greedy trace: the scan reuses the arrow at 6, then places a second arrow at 12](assets/01-greedy-interval-trace.gif)

The static version of the same trace is available as `02-greedy-interval-trace-fallback.png`. It shows the final two arrow positions and all four intervals.

The answer is `2`.

## Kotlin solution

```kotlin
// 452. Minimum Number of Arrows to Burst Balloons
// https://leetcode.com/problems/minimum-number-of-arrows-to-burst-balloons/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Sort the balloons by end position. Shoot at the end of the first balloon and
//   only shoot again when the next balloon starts after the last arrow.
//
// Complexity: time O(n log n), space O(1) extra

class Solution {
    fun findMinArrowShots(points: Array<IntArray>): Int {
        points.sortWith { a, b -> a[1].compareTo(b[1]) }
        var arrows = 1
        var last = points[0][1]
        for (i in 1 until points.size) {
            if (points[i][0] > last) {
                arrows++
                last = points[i][1]
            }
        }
        return arrows
    }
}
```

`sortWith` orders the array by `a[1]`, the end coordinate. `compareTo` compares integer values without subtracting them, which avoids overflow in a comparator when endpoints are large.

The first interval establishes the initial arrow. The loop starts at index `1` because that interval has already been covered. When `points[i][0] > last`, the current interval begins beyond the existing arrow, so the algorithm places a new arrow at its end. Otherwise, the current arrow lies inside the interval and no state change is required.

## Python solution

```python
# 452. Minimum Number of Arrows to Burst Balloons
# https://leetcode.com/problems/minimum-number-of-arrows-to-burst-balloons/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Sort the balloons by end position. Shoot at the end of the first balloon and
#   only shoot again when the next balloon starts after the last arrow.
#
# Complexity: time O(n log n), space O(1) extra

from typing import List

class Solution:
    def findMinArrowShots(self, points: List[List[int]]) -> int:
        points.sort(key=lambda x: x[1])
        arrows = 1
        last = points[0][1]
        for start, end in points[1:]:
            if start > last:
                arrows += 1
                last = end
        return arrows
```

Python's `list.sort` also sorts in place. The key function reads the right endpoint of each interval. Tuple unpacking in the loop gives the current interval's two endpoints directly.

The update order matters. When a new arrow is required, increment the count and move `last` to the current interval's end. If the interval overlaps the current arrow, leave `last` unchanged. Moving it for every interval would be incorrect because it could move the arrow past the intersection shared by the intervals already covered.

The slice `points[1:]` creates a new list containing all intervals except the first. This does not change the result, but it uses additional linear memory. A Python implementation that iterates by index or with `itertools.islice` can avoid that slice allocation.

## Why the greedy choice is optimal

Let the first interval after sorting by end be `I = [s, e]`, where `e` is the smallest right endpoint among all remaining intervals.

Every valid solution must shoot an arrow somewhere inside `I`. Take an optimal solution and consider the arrow that bursts `I`. Its position is some coordinate `p` where `s <= p <= e`.

We can move that arrow from `p` to `e` without increasing the number of arrows or leaving any previously covered interval unburst. For any other interval covered by the arrow at `p`, its left endpoint is at most `p`, and its right endpoint is at least `p`. Since `e` is the smallest right endpoint among the remaining intervals, that interval's right endpoint is at least `e`. Its left endpoint is also at most `p`, which is at most `e`. Therefore, it still contains `e`.

So there is an optimal solution whose first arrow is at `e`. The algorithm makes exactly that choice. It then removes every interval containing `e` from consideration and applies the same reasoning to the remaining intervals.

Repeating this argument establishes that every greedy arrow can be part of an optimal solution. Once the scan finishes, every interval has been covered, so the number of arrows returned is minimum.

## Complexity analysis

Let `n` be the number of balloons.

| Operation | Time |
|---|---:|
| Sort by end coordinate | `O(n log n)` |
| Scan the sorted intervals | `O(n)` |
| Total | `O(n log n)` |

The scan uses constant state: two integer variables for the count and last arrow coordinate, plus loop variables. However, the total auxiliary-space bound depends on the sorting implementation.

The supplied comments say `O(1) extra`, describing the scan state and excluding sorting workspace. That is not a strict end-to-end bound. Python's Timsort can use `O(n)` temporary storage, and the `points[1:]` slice also allocates `O(n)` references. Kotlin/JVM object-array sorting can also use temporary storage. A precise portable statement for these supplied implementations is `O(n log n)` time and up to `O(n)` auxiliary space, including sorting and the Python slice. The input array/list is sorted in place.

## Edge cases worth checking

| Input | Expected output | Reason |
|---|---:|---|
| `[[5,7]]` | `1` | One interval needs one arrow. |
| `[[1,2],[2,3]]` | `1` | The shared endpoint `2` bursts both. |
| `[[1,2],[3,4]]` | `2` | The intervals do not overlap. |
| `[[1,10],[2,3],[4,5]]` | `2` | The short intervals need separate shots at 3 and 5. |
| `[[1,6],[2,6],[3,6]]` | `1` | All intervals share the endpoint 6. |
| `[[-5,-1],[-2,0],[1,3]]` | `2` | Negative coordinates work with the same comparisons. |

A common bug is changing the condition to `start >= last`. That treats intervals as half-open and adds an unnecessary arrow when one balloon starts exactly where the previous arrow lands.

Another mistake is sorting by start coordinate but keeping the same update logic. The proof depends on selecting the smallest end coordinate first. Sorting by the wrong endpoint removes the property that makes the greedy choice safe.

## When this pattern applies

This is the same interval greedy pattern used when selecting the minimum number of points that hit every interval. The intervals can represent time windows, ranges on a number line, or coverage requirements. The key condition is that one selected point can satisfy every interval containing it.

For a related problem, compare this with interval scheduling, where the objective is to select the maximum number of non-overlapping intervals. Both approaches sort by end time, but their decisions differ: interval scheduling accepts an interval when it starts after the last accepted end, while this problem places a point at an interval's end and reuses it for every interval containing that point.

## References and implementations

- [LeetCode 452: Minimum Number of Arrows to Burst Balloons](https://leetcode.com/problems/minimum-number-of-arrows-to-burst-balloons/)
- Kotlin source path: `kotlin/0452-minimum-number-of-arrows-to-burst-balloons.kt`
- Python source path: `python/0452-minimum-number-of-arrows-to-burst-balloons.py`

The implementations above preserve the supplied algorithm and interfaces. The complexity note clarifies the extra memory used by sorting and, in Python, the slice.
