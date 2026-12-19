---
title: "LeetCode 11: Container With Most Water"
source: article.md
---

**Difficulty:** Medium  
**Study list:** Top Interview 150  
**Pattern:** Two pointers + greedy elimination  
**Time:** \(O(n)\)  
**Auxiliary space:** \(O(1)\)

[Problem statement on LeetCode](https://leetcode.com/problems/container-with-most-water/)

## The decision that makes this linear

The maximum-area container is not necessarily formed by the tallest two lines. Its area depends on both the distance between the lines and the shorter boundary. That second condition is what makes the two-pointer solution work.

Given an array `height`, choose two indices \(i < j\). The walls are vertical, so the water level cannot rise above the shorter wall. The area is

\[
A(i,j)=\min(height[i],height[j])\times(j-i)
\]

Return the largest area among all pairs.

For the standard example:

```text
height = [1,8,6,2,5,4,8,3,7]
output = 49
```

The optimal pair is index 1 (height 8) and index 8 (height 7). The width is \(8-1=7\), the limiting height is \(\min(8,7)=7\), and the area is \(7\times7=49\).

The important constraint is \(2 \le n \le 10^5\), with each height between 0 and \(10^4\). Trying every pair is too expensive at that input size. The problem statement and constraints are from [LeetCode 11](https://leetcode.com/problems/container-with-most-water/).

## Start with the direct solution

A straightforward implementation checks every pair:

```python
best = 0
for left in range(len(height)):
    for right in range(left + 1, len(height)):
        area = min(height[left], height[right]) * (right - left)
        best = max(best, area)
```

This is useful as a correctness baseline. It evaluates every legal container, so it cannot miss the optimum.

But it performs

\[
\sum_{i=0}^{n-1}(n-i-1)=\frac{n(n-1)}{2}
\]

pair evaluations. That is \(O(n^2)\) time. At \(n=100,000\), the number of pairs is 4,999,950,000. The repeated work is not in the area formula. It is in considering pairs that can already be ruled out by a simple geometric observation.

## The two-pointer observation

Start with the widest possible pair:

- `left = 0`
- `right = n - 1`

At each step, calculate the area using those two boundaries and update `best`.

Then move the pointer at the shorter wall inward.

Why the shorter wall?

Suppose the left wall is shorter:

\[
height[left] \le height[right]
\]

The current area is therefore

\[
height[left]\times(right-left)
\]

Now consider keeping the left wall and moving the right wall to any index \(k < right\). The new width is smaller, and the new limiting height cannot exceed `height[left]`:

\[
\min(height[left],height[k])\le height[left]
\]

Therefore,

\[
\min(height[left],height[k])\times(k-left)
\le height[left]\times(k-left)
< height[left]\times(right-left)
\]

No pair that keeps the current shorter wall can improve on the area already evaluated. The only remaining possibility for a better answer must use a different left boundary. So we discard the shorter left wall by incrementing `left`.

The argument is symmetric when the right wall is shorter.

This is the greedy step: discard a boundary only after proving that every still-unexamined pair retaining it is dominated by the current pair.

### What if both walls have equal height?

The implementation uses:

```kotlin
if (height[left] < height[right]) left++ else right--
```

When the heights are equal, it moves the right pointer. That is safe. Either boundary is a limiting wall, and retaining either one while reducing the width cannot produce a larger area than the current pair. Moving either pointer preserves the elimination argument.

## Walk through the example

Input:

```text
height = [1,8,6,2,5,4,8,3,7]
```

The first pair spans the full width. Its area is \(1\times8=8\). The left wall is shorter, so the next candidate must use a new left boundary.

| Step | `left` | `right` | Heights | Width | Area | `best` | Move |
|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | 0 | 8 | 1, 7 | 8 | 8 | 8 | left |
| 2 | 1 | 8 | 8, 7 | 7 | 49 | 49 | right |
| 3 | 1 | 7 | 8, 3 | 6 | 18 | 49 | right |
| 4 | 1 | 6 | 8, 8 | 5 | 40 | 49 | right |
| 5 | 1 | 5 | 8, 4 | 4 | 16 | 49 | right |
| 6 | 1 | 4 | 8, 5 | 3 | 15 | 49 | right |
| 7 | 1 | 3 | 8, 2 | 2 | 4 | 49 | right |
| 8 | 1 | 2 | 8, 6 | 1 | 6 | 49 | right |

At step 2, the algorithm finds area 49. Notice that the left wall is now 8 and the right wall is 7. The right wall limits the water, so moving the left wall would only reduce width while keeping the limiting height at most 7. The right pointer moves instead.

At step 4, the walls are equal (8 and 8). The code moves `right`. The current area is 40, and retaining either wall with a narrower interval cannot improve on 40. The best answer remains 49.

The pointers meet after these eight evaluations. Every discarded boundary was eliminated only after its remaining pairs were proven unable to beat the current area. The answer is 49.

![Animated two-pointer walkthrough](assets/two-pointer-walkthrough.gif)

If a platform or Markdown renderer does not play the GIF, use the static trace: [two-pointer-walkthrough-static.png](assets/two-pointer-walkthrough-static.png).

## The algorithm

The implementation needs only three variables:

- `left`: the index of the current left boundary.
- `right`: the index of the current right boundary.
- `best`: the largest area evaluated so far.

The loop continues while `left < right`, because two distinct lines are required to form a container.

Each iteration has the same order:

1. Compute the current area.
2. Update `best`.
3. Move the pointer at the shorter wall.

Updating `best` before moving is important. The pair at the current boundaries is a valid candidate and must be evaluated before either boundary is discarded.

## Kotlin solution

File: [`kotlin/0011-container-with-most-water.kt`](https://github.com/synchz/leetcode/blob/main/kotlin/0011-container-with-most-water.kt)

```kotlin
class Solution {
    fun maxArea(height: IntArray): Int {
        var left = 0
        var right = height.size - 1
        var best = 0
        while (left < right) {
            val area = minOf(height[left], height[right]) * (right - left)
            if (area > best) best = area
            if (height[left] < height[right]) left++ else right--
        }
        return best
    }
}
```

`minOf` selects the limiting wall. `right - left` is the horizontal distance between the walls, not the number of array elements in the inclusive interval. Multiplying them gives the area.

The strict comparison is intentional. If the heights are equal, the `else` branch moves `right`. As shown above, either move is safe.

The maximum possible area under the official constraints is bounded by

\[
10^4 \times (10^5-1)=999,990,000
\]

which fits in a signed 32-bit Kotlin `Int` (maximum 2,147,483,647). No wider numeric type is required for these constraints.

## Python solution

File: [`python/0011-container-with-most-water.py`](https://github.com/synchz/leetcode/blob/main/python/0011-container-with-most-water.py)

```python
class Solution:
    def maxArea(self, height: list[int]) -> int:
        left, right = 0, len(height) - 1
        best = 0
        while left < right:
            area = min(height[left], height[right]) * (right - left)
            if area > best:
                best = area
            if height[left] < height[right]:
                left += 1
            else:
                right -= 1
        return best
```

The control flow is the same as Kotlin. Python integers have arbitrary precision, so the area calculation does not have the fixed-width integer bound that Kotlin `Int` has. Under the problem constraints, both implementations return the same result.

## Why the algorithm is correct

We can prove correctness through a boundary-elimination invariant.

**Invariant:** Before each iteration, every pair eliminated by earlier pointer moves has area no greater than an area that was already evaluated. Therefore, no eliminated pair can contain a value greater than `best` at the end of the algorithm.

Initially, no pair has been eliminated, so the invariant holds.

Assume `height[left] <= height[right]`. The current pair is evaluated. For any remaining pair that keeps this `left` index and chooses a right endpoint \(k < right\), its width is strictly smaller than `right - left`, and its limiting height is at most `height[left]`. Its area is therefore strictly smaller than the current pair's area. Since the current pair has already been evaluated, eliminating this `left` index cannot remove a better answer.

When `height[right] < height[left]`, the symmetric argument proves that every remaining pair retaining the current `right` index is dominated by the current pair. Eliminating `right` is safe.

Thus, each iteration preserves the invariant. The loop terminates because exactly one pointer moves inward on every iteration, so the distance between the pointers decreases by one. When `left == right`, no valid pair remains to evaluate.

Every pair is either evaluated or eliminated by a proof that it cannot beat an evaluated pair. The maximum evaluated area is therefore the global maximum.

## Complexity analysis

Let \(n\) be the length of `height`.

| Cost | Analysis |
|---|---|
| Time | \(O(n)\) |
| Auxiliary space | \(O(1)\) |
| Area calculation | \(O(1)\) per iteration |
| Pointer movement | Exactly one index per iteration |

The pointers begin \(n-1\) positions apart. Each loop iteration moves one pointer by exactly one position, so there are at most \(n-1\) iterations. Each iteration performs a constant number of array reads, comparisons, arithmetic operations and assignments. Total time is \(O(n)\).

The algorithm does not allocate a second array, stack, map or collection. It uses only `left`, `right`, `area` and `best`, so auxiliary space is \(O(1)\). The input array is not counted as auxiliary space.

## Edge cases worth checking

| Input | Expected output | Reason |
|---|---:|---|
| `[1,1]` | 1 | The only possible pair has width 1 and height 1. |
| `[0,0]` | 0 | The limiting height is zero. |
| `[0,5,0]` | 0 | Every pair has a zero-height boundary. |
| `[5,5,5,5]` | 15 | The widest pair is optimal: \(5\times3\). |
| `[1,2,1]` | 2 | The outer pair has area \(1\times2\). |
| `[1,8,6,2,5,4,8,3,7]` | 49 | The optimal pair is indices 1 and 8. |

### Common mistakes

**Moving the taller pointer.** The shorter wall determines the water level. Moving the taller wall reduces width without removing the limiting height, so it cannot improve the current area.

**Using the taller height in the formula.** The container leaks at the shorter wall. Use `min(height[left], height[right])`.

**Using the inclusive element count as width.** The horizontal distance is `right - left`, not `right - left + 1`.

**Updating the answer after moving a pointer.** That skips the valid pair currently under consideration. Evaluate and update first, then move.

**Using nested loops for the final solution.** Brute force is a useful baseline, but it does not meet the linear-time target for the maximum input size.

## When this pattern is useful

This is a useful example of two pointers with a proof-based greedy move. It is not enough that two pointers happen to reduce the search space. The key is that the algorithm can explain why an entire group of candidates is no longer worth checking.

Look for the same structure when:

- A candidate is bounded by two endpoints.
- One endpoint is the limiting factor.
- Moving the non-limiting endpoint cannot improve the objective.
- The search interval shrinks monotonically.

Do not apply the rule mechanically to every array problem. The elimination proof depends on this problem's area formula: width decreases as pointers converge, and the shorter boundary caps the height.

## Further practice

- [LeetCode 42: Trapping Rain Water](https://leetcode.com/problems/trapping-rain-water/) explores water bounded by heights, but the objective and pointer reasoning are different.
- [LeetCode 167: Two Sum II](https://leetcode.com/problems/two-sum-ii-input-array-is-sorted/) uses two pointers with a sorted-array invariant.
- [LeetCode 15: 3Sum](https://leetcode.com/problems/3sum/) combines sorting and a two-pointer scan.

## References and implementations

- [Official problem: Container With Most Water](https://leetcode.com/problems/container-with-most-water/)
- [Kotlin implementation in synchz/leetcode](https://github.com/synchz/leetcode/blob/main/kotlin/0011-container-with-most-water.kt)
- [Python implementation in synchz/leetcode](https://github.com/synchz/leetcode/blob/main/python/0011-container-with-most-water.py)

The Kotlin and Python implementations above match the verified repository files. The explanation uses the same pointer comparison, tie behavior, update order and return value.
