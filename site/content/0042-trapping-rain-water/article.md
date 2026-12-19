---
title: "LeetCode 42: Trapping Rain Water"
cover: lc42-cover.png
source: article.md
---

**Hard · Top Interview 150 · Two Pointers**

![LeetCode 42 cover: two pointers track the boundaries of an elevation map while blue regions represent trapped water.](assets/lc42-cover.png)

The key decision in this problem is which side can be processed without knowing the exact water level on the other side. Once that is clear, the solution needs one scan and a constant amount of extra state.

Given an array of non-negative bar heights, with every bar having width `1`, return the total amount of water that remains between the bars after rain. For example, `[0,1,0,2,1,0,1,3,2,1,2,1]` traps `6` units.

The supplied Kotlin and Python implementations use two pointers, one running maximum for each side, and a running water total. Both run in **O(n) time and O(1) auxiliary space**.

## The quantity we need at each index

For an index `i`, water cannot rise above the shorter of the tallest bars on its two sides. Define:

- `leftMax[i]` as the maximum height from index `0` through `i`.
- `rightMax[i]` as the maximum height from index `i` through `n - 1`.

The water above the bar is therefore:

\[
waterAt(i)=\max(0,\min(leftMax[i],rightMax[i])-height[i])
\]

The `max(0, ...)` makes the non-negative result explicit. Because each maximum includes the current bar, the expression cannot be negative for a valid elevation map, so the implementations do not need that extra operation.

The total is the sum over all indices. The two arrays are one way to obtain the required maxima, but they are not the only way.

## Start with the direct approach

A direct solution examines every position. For each index, scan left to find its tallest wall, scan right to find the other tallest wall, then add the difference between the shorter wall and the current height.

The formula is simple, but the same bars are scanned repeatedly. With `n` positions, the work can grow to O(n²). The constraint allows up to `2 * 10^4` bars, so repeating two scans for every position is unnecessary work.

A prefix/suffix solution removes that repetition. Build `leftMax[]` from left to right, build `rightMax[]` from right to left, then sum the water at each position. That takes O(n) time, but stores two additional arrays of length `n`, so auxiliary space is O(n).

The remaining question is whether we can make the same decision while scanning from both ends and avoid storing those arrays.

## The two-pointer observation

Keep `left` and `right` at the unprocessed ends of the array. Also keep:

- `leftMax`: the tallest bar already encountered from the left.
- `rightMax`: the tallest bar already encountered from the right.
- `water`: the total amount accumulated so far.

At each iteration, compare the current endpoint heights, `height[left]` and `height[right]`.

If the left endpoint is shorter, the right endpoint itself is already at least as tall as the left endpoint. The right-side maximum is therefore high enough to support the current left position. Its exact final water level is determined by `leftMax`, so this position can be resolved now:

- If `height[left] >= leftMax`, update `leftMax`.
- Otherwise, add `leftMax - height[left]` to `water`.
- Move `left` one position inward.

When the right endpoint is shorter or equal, apply the symmetric operation on the right. The code uses the `else` branch for equality, so ties move the right pointer.

The comparison is between the current endpoint heights, not between `leftMax` and `rightMax`. The pointer history guarantees that the selected side is safe to finalize. When the left endpoint is selected, the right endpoint is taller than it, and the right-side maximum is at least that endpoint. The symmetric argument applies when the right endpoint is selected.

## Walk through the example

Use the first official example:

```text
height = [0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1]
answer = 6
```

Initially, `left = 0`, `right = 11`, and both maxima and the total are zero. The first comparison sees heights `0` and `1`, so the left side is processed. Its height equals `leftMax`, which stays zero, and the pointer advances.

The next left positions contribute as the scan continues. At index `2`, the running left maximum is `1`, so the bar of height `0` contributes one unit. At index `4`, the left maximum is `2`, and the bar of height `1` contributes one more. Later, the right pointer moves inward when its endpoint is no taller than the left endpoint. The right-side maximum then accounts for the water resolved from that end.

The animation below follows every iteration of the supplied implementation. The pointer labels, running maxima and total are updated in the same order as the code.

![Animated two-pointer flowchart for LeetCode 42. The active endpoint, leftMax, rightMax, and running water total change as the scan processes the example array.](assets/lc42-operation-flow.gif)

*The blue regions show water in the completed elevation map. The state panel shows the algorithm's running total, which increases only when a processed bar is below its side's maximum.*

A compact state trace is also available in [`lc42-flow-trace.png`](assets/lc42-flow-trace.png) if the destination cannot play animated GIFs. The fallback is a replacement for the animation, not an additional figure to display beside it.

## Implementation

### Kotlin

Source: [`kotlin/0042-trapping-rain-water.kt`](https://github.com/synchz/leetcode/blob/main/kotlin/0042-trapping-rain-water.kt)

```kotlin
class Solution {
    fun trap(height: IntArray): Int {
        var left = 0
        var right = height.size - 1
        var leftMax = 0
        var rightMax = 0
        var water = 0
        while (left < right) {
            if (height[left] < height[right]) {
                if (height[left] >= leftMax) {
                    leftMax = height[left]
                } else {
                    water += leftMax - height[left]
                }
                left++
            } else {
                if (height[right] >= rightMax) {
                    rightMax = height[right]
                } else {
                    water += rightMax - height[right]
                }
                right--
            }
        }
        return water
    }
}
```

### Python

Source: [`python/0042-trapping-rain-water.py`](https://github.com/synchz/leetcode/blob/main/python/0042-trapping-rain-water.py)

```python
class Solution:
    def trap(self, height: List[int]) -> int:
        left = 0
        right = len(height) - 1
        left_max = 0
        right_max = 0
        water = 0
        while left < right:
            if height[left] < height[right]:
                if height[left] >= left_max:
                    left_max = height[left]
                else:
                    water += left_max - height[left]
                left += 1
            else:
                if height[right] >= right_max:
                    right_max = height[right]
                else:
                    water += right_max - height[right]
                right -= 1
        return water
```

LeetCode provides the `List` type in its Python environment. The repository file includes `from typing import List` for a standalone module. The Kotlin code uses `IntArray`, which matches the platform method signature.

### What each update does

The branch first decides which endpoint is safe to resolve. The inner condition then compares that bar with the maximum already seen on its side.

When the bar is at least as tall as the recorded maximum, it becomes the new maximum and contributes no water. Otherwise, the difference between the maximum and the bar is trapped water. The pointer moves only after that contribution has been recorded.

The order matters. Updating the maximum before calculating the gap would erase the previous boundary and incorrectly add zero. Moving the pointer before reading the current height would process the next position instead of the one selected by the comparison.

## Why the greedy pointer move is correct

Consider an iteration where `height[left] < height[right]`. The current right endpoint is a wall taller than the current left bar. It is part of the right side of the left position, so the maximum wall to the right is at least `height[right]`, and therefore strictly greater than `height[left]`.

The water level at `left` is:

\[
\min(leftMax, rightMaxForLeft)-height[left]
\]

Since the right-side maximum is already greater than the current left height, the limiting side is the left maximum. The amount is exactly `leftMax - height[left]` when the current bar is below that maximum, and zero when it establishes a new maximum. No future bar can change that result because the current right endpoint already supplies a sufficient wall on the opposite side.

The right branch is symmetric. If `height[right] <= height[left]`, the current left endpoint supplies a sufficient wall for the right position. The code resolves the right position using `rightMax` and moves `right` inward.

This gives the loop invariant: **every index outside the inclusive interval `[left, right]` has been processed exactly once, and its trapped water has been added to `water` using the correct limiting boundary.** The two running maxima summarize the processed boundaries needed to resolve the next position.

Each iteration moves exactly one pointer inward. The interval shrinks, so the loop terminates when `left == right`. The remaining position cannot add water after convergence. The pointer-selection invariant guarantees that if this position were below both limiting maxima, the algorithm would have selected and processed it before the other pointer reached it. Every other index has already been resolved, so `water` is the total answer.

## Complexity analysis

Let `n` be the number of bars.

| Approach | Time | Auxiliary space | Reason |
|---|---:|---:|---|
| Scan both sides for every index | O(n²) | O(1) | Each position can trigger two linear scans. |
| Prefix and suffix maxima | O(n) | O(n) | Two passes build maxima arrays, then one pass sums water. |
| Two pointers | O(n) | O(1) | Each iteration moves one pointer inward; only scalar state is stored. |

For the two-pointer solution, `left` starts at `0` and only increases. `right` starts at `n - 1` and only decreases. Across the complete loop, there are at most `n - 1` iterations, and each iteration performs a constant number of comparisons and arithmetic operations. The total time is O(n).

The algorithm stores five integer variables: two pointers, two maxima and the accumulated water. It does not allocate a second array, stack or recursion frame. Auxiliary space is O(1), excluding the input array.

The maximum possible answer is bounded by the total volume under the maximum height across at most `n` positions. With `n <= 2 * 10^4` and `height[i] <= 10^5`, the result is at most `2 * 10^9`, which fits a signed 32-bit integer. The provided Kotlin and Python implementations therefore use the expected platform types without a wider accumulator.

## Edge cases and mistakes to watch for

- **One bar:** `[5]` returns `0`. The loop does not run because both pointers start at the same index.
- **No basin:** `[1, 2, 3, 4]` returns `0`. Every processed bar either updates a maximum or contributes a zero gap.
- **Descending terrain:** `[4, 3, 2, 1]` returns `0`. The right side is repeatedly processed and no lower bar is enclosed by a taller right boundary.
- **Equal endpoints:** `[3, 0, 3]` returns `3`. The `else` branch processes the right side on a tie. Processing either side is safe because both endpoints provide the same height.
- **Multiple basins:** `[4, 2, 0, 3, 2, 5]` returns `9`. The algorithm does not need to identify basins explicitly; each index contributes its own water amount.
- **Zero-height bars:** `[0, 0, 0]` returns `0`. A zero is a valid elevation, not a special sentinel.

A common mistake is to add `leftMax - height[left]` and `rightMax - height[right]` for every position without first proving that the opposite side is high enough. The pointer comparison is the proof that makes the local calculation valid. Another mistake is comparing only the running maxima and then changing the branch without keeping the pointer invariant aligned with the implementation. Keep the comparison and update order together.

## Alternative: monotonic stack

A monotonic decreasing stack can also solve the problem in O(n) time and O(n) auxiliary space. It stores indices of bars whose right boundary has not yet been found. When a taller bar arrives, pop a basin bottom and calculate the bounded height using the new right wall and the stack's new top as the left wall.

That approach is useful when the interview focuses on identifying basin boundaries or when the stack pattern is the learning objective. For this implementation, I prefer the two-pointer version because it has less state and no auxiliary collection. The trade-off is that its correctness depends on understanding why the shorter current endpoint can be finalized.

## References and source code

- [LeetCode 42: Trapping Rain Water](https://leetcode.com/problems/trapping-rain-water/), official statement, examples and constraints.
- [Kotlin implementation in synchz/leetcode](https://github.com/synchz/leetcode/blob/main/kotlin/0042-trapping-rain-water.kt).
- [Python implementation in synchz/leetcode](https://github.com/synchz/leetcode/blob/main/python/0042-trapping-rain-water.py).

The code links point to the repository implementations reviewed for this article. The article explains the same branch conditions and update order. Source code is distributed under the repository's MIT License.
