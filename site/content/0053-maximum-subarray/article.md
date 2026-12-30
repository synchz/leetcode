---
title: "Maximum Subarray: Deriving Kadane's Algorithm from the Previous Ending Sum"
cover: lc53-cover.png
source: article.md
---

At each position in an array, there are two ways to build a subarray ending at that position. Start with the current element, or extend a contiguous subarray that ended one position earlier.

For LeetCode 53, we only need the better of those two choices and the largest sum encountered so far. This is Kadane's algorithm. The important part is understanding why discarding the other candidates cannot change the answer.

## Define the problem

[LeetCode 53: Maximum Subarray](https://leetcode.com/problems/maximum-subarray/) is a Medium problem from the Top Interview 150 list.

Find the maximum sum of any nonempty contiguous segment of the input array. Return the sum, rather than the segment or its indices.

```text
nums = [-2, 1, -3, 4, -1, 2, 1, -5, 4]
answer = 6
segment = [4, -1, 2, 1]
```

The segment occupies indices 3 through 6, inclusive. We cannot remove the `-1` in the middle because the remaining elements would no longer be contiguous.

The official constraints are:

- `1 <= nums.length <= 100000`
- `-10000 <= nums[i] <= 10000`

The array is never empty, but every value can be negative. A solution must return a valid negative sum in that case.

## Start with the enumeration approach

Choose a starting index `left`, then extend the end index `right` one position at a time. At each extension, add the new element to a running sum and update the best result.

```python
def exhaustive(nums: list[int]) -> int:
    best = nums[0]
    for left in range(len(nums)):
        total = 0
        for right in range(left, len(nums)):
            total += nums[right]
            best = max(best, total)
    return best
```

This considers every possible contiguous segment exactly once. Recomputing each sum from scratch would cost O(n³) time. Keeping a running sum for each starting index improves that to O(n²), with O(1) auxiliary space.

For an array of 100,000 elements, there are 5,000,050,000 candidate segments. Even though each extension costs constant time, visiting all of them is unnecessary.

Look at the segments ending at a particular position. If one has a sum of 3 and another has a sum of 7, appending the same next element to both preserves the difference between them. The smaller sum cannot become better than the larger one through an identical extension.

That is the repeated work we can eliminate.

## Derive the two-state solution

Let `current` hold the maximum sum of a nonempty subarray ending exactly at the most recently processed index. Let `best` hold the maximum sum of any nonempty subarray contained in the processed prefix.

These are different quantities. A good subarray ending at an earlier position may remain the global answer even after the current ending sum decreases.

When the next element is `x = nums[i]`, a subarray ending at `i` either contains just `x`, or extends a nonempty segment ending at `i - 1`. Among all possible extensions, the previous `current` is the only sum we need to retain.

```text
current = max(x, current + x)
best = max(best, current)
```

The first assignment compares starting again with extending the previous best ending segment. The second records the largest ending sum seen anywhere in the input.

If the previous `current` is negative, starting at `x` is better. If it is positive, extending is better. When it is zero, both choices produce the same sum.

Initialize both variables with `nums[0]` and iterate from index 1. This makes each state describe an actual nonempty subarray from the start, without a special case for negative inputs.

This is dynamic programming with a constant amount of state. A full table of ending sums would work, but each state depends only on its predecessor, so retaining the table buys us nothing for the requested output.

## Walk through the official example

The animation follows the same two assignments as the implementations below. The decision checks whether the singleton `nums[i]` is at least as good as extending the previous `current`. Ties can be labeled as restarts in the visual because only the sum is returned.

![Animated Kadane flowchart showing restart and extension decisions, current ending sum, and best sum for the nine-element example.](assets/lc53-kadane-flow.gif)

*At every index, update the ending sum first and then compare it with the largest sum seen so far.*

Here are all the states after the two assignments at each position.

| Index | nums[i] | Previous current + nums[i] | Decision | current | best |
| ---: | ---: | ---: | --- | ---: | ---: |
| 0 | -2 | N/A | Initialize | -2 | -2 |
| 1 | 1 | -1 | Restart | 1 | 1 |
| 2 | -3 | -2 | Extend | -2 | 1 |
| 3 | 4 | 2 | Restart | 4 | 4 |
| 4 | -1 | 3 | Extend | 3 | 4 |
| 5 | 2 | 5 | Extend | 5 | 5 |
| 6 | 1 | 6 | Extend | 6 | 6 |
| 7 | -5 | 1 | Extend | 1 | 6 |
| 8 | 4 | 5 | Extend | 5 | 6 |

Pause at index 4. The next value is `-1`, and the previous ending sum is 4. Should we restart because the new element is negative?

Restarting produces -1. Extending produces 3, which is better. Negative elements can belong to an optimal subarray when they connect useful positive values.

At index 6, `current` reaches 6. The final two elements reduce the ending sum and then increase it to 5. Neither operation changes `best`, which remains 6. Returning `current` instead would give the wrong answer for this example.

## Kotlin implementation

The [Kotlin solution](https://github.com/synchz/leetcode/blob/main/kotlin/0053-maximum-subarray.kt) uses the two-state recurrence directly.

```kotlin
class Solution {
    fun maxSubArray(nums: IntArray): Int {
        var current = nums[0]
        var best = nums[0]
        for (i in 1 until nums.size) {
            current = maxOf(nums[i], current + nums[i])
            best = maxOf(best, current)
        }
        return best
    }
}
```

`1 until nums.size` excludes the upper bound and produces an empty iteration range for a single-element input. That input returns its only value without any additional handling.

Both arguments to `maxOf` are evaluated before the assignment to `current`, so the addition uses the ending sum from the preceding index. Only after this update do we compare it with `best`.

A Kotlin `Int` is sufficient for the official constraints: the magnitude of any candidate sum is at most `100000 * 10000 = 1000000000`, within the signed 32-bit integer range. For a different problem with larger bounds, use `Long` for the running sums and a suitable return type.

## Python implementation

The [Python solution](https://github.com/synchz/leetcode/blob/main/python/0053-maximum-subarray.py) uses the same recurrence. The import below makes the snippet usable outside the LeetCode environment.

```python
from typing import List

class Solution:
    def maxSubArray(self, nums: List[int]) -> int:
        current = best = nums[0]
        for i in range(1, len(nums)):
            current = max(nums[i], current + nums[i])
            best = max(best, current)
        return best
```

The two variables initially hold the same integer value. Updating `current` later does not update `best`; integers are immutable, and the assignment binds the name to the new value.

Using an indexed range instead of iterating over `nums[1:]` avoids allocating a copied slice. Python integers also do not overflow at the fixed 32-bit boundary.

Both implementations leave the input array unchanged.

## Why the recurrence is correct

Use induction over the processed positions. After processing index `i`, maintain two invariants:

1. `current` equals the largest sum of any nonempty subarray whose last index is `i`.
2. `best` equals the largest sum of any nonempty subarray whose last index is at most `i`.

At index 0, the only available segment is `[nums[0]]`. Initializing both variables with that value satisfies both invariants.

Assume the invariants hold at `i - 1`. Every nonempty segment ending at `i` either starts at `i` or has at least two elements. In the second case, removing the last element leaves a nonempty contiguous segment ending at `i - 1`.

By the induction hypothesis, its sum cannot exceed the previous `current`. Appending `nums[i]` preserves this ordering. The largest extension therefore has sum `current + nums[i]`. Comparing that attainable sum with `nums[i]` finds the optimum ending at `i`.

Every segment in the prefix through `i` either ends earlier or ends at `i`. The former category has maximum sum equal to the previous `best`; the latter has maximum sum equal to the newly computed `current`. Taking their maximum preserves the second invariant.

The loop advances one index per iteration and terminates after index `n - 1`, where `n = nums.size` in Kotlin or `len(nums)` in Python. The second invariant then covers every possible nonempty subarray, so returning `best` is correct.

## Time and space complexity

Let `n` be the number of input elements. The following costs assume constant-time arithmetic over the bounded input values.

| Approach | Time | Auxiliary space |
| --- | --- | --- |
| Enumerate and recompute every sum | O(n³) | O(1) with index loops |
| Enumerate with a running sum | O(n²) | O(1) |
| Dynamic programming table | O(n) | O(n) |
| Kadane's algorithm | O(n) | O(1) |
| Divide and conquer with crossing scan | O(n log n) | O(log n) recursion |

Kadane's algorithm performs `n - 1` iterations after initialization. Each iteration performs one addition and two maximum comparisons, along with constant-time array access. The time bound is O(n) in the best, average and worst cases because there is no early exit. In fact, the running time is Θ(n); an unexamined element could change the optimum.

Only two sum variables and loop state are needed, regardless of the input length. The input does not count as auxiliary space, and the scalar output requires O(1) space. Neither solution sorts the array, copies a slice, or builds a table.

## Edge cases that matter

| Input | Expected sum | Reason |
| --- | ---: | --- |
| `[1]` | 1 | Initialization is sufficient |
| `[-7]` | -7 | A segment must be nonempty |
| `[-8, -3, -6, -2, -5, -4]` | -2 | Select the least negative element |
| `[0, 0, 0]` | 0 | Equal sums are valid |
| `[5, 4, -1, 7, 8]` | 23 | The full array is optimal |
| `[4, -10, 3, 4]` | 7 | A negative prefix should be discarded |
| `[5, -1, 5]` | 9 | A negative element can connect positives |
| 100,000 copies of 10,000 | 1,000,000,000 | Maximum permitted positive total |

A common mistake is initializing `best = 0` or clamping every ending sum to zero before comparing it with `best`. With an entirely negative array, this can return 0 even though no valid segment has that sum. Initializing from `nums[0]` makes the nonempty constraint part of the state itself.

Also avoid resetting merely because the new element is negative. The restart decision depends on the *previous ending sum*, not the sign of the new value.

## Interview follow-up: return the segment or use divide and conquer

For the original task, I would keep the two-variable implementation. Storing every intermediate sum or adding index tracking makes the code more complicated without changing the scalar answer.

If the interviewer asks for the actual segment, track the starting index of `current` and the start and end indices associated with `best`. When starting again beats extension, set the current start to `i`. When the new `current` exceeds `best`, save the current start and end. Choose a tie policy explicitly if the requirements specify shortest, longest or earliest segment. Returning an index pair adds only constant storage; copying the segment itself costs O(k) time and space for a segment of length `k`.

The official follow-up asks for divide and conquer. Split the array at the midpoint, find the best segment entirely in each half, and find the best segment crossing the split by combining a maximum suffix of the left half with a maximum prefix of the right half. With scans at each recursive level, the cost follows `T(n) = 2T(n/2) + O(n)`, giving O(n log n) time and O(log n) call stack space when passing index bounds.

A richer divide and conquer summary can retain total sum, maximum nonempty prefix, maximum nonempty suffix and maximum subarray sum for each interval. Combining two summaries takes O(1), which gives O(n) construction time and O(log n) stack space for a balanced recursive implementation. The same combination rule is useful for segment trees when updates and repeated range queries enter the requirements.

For one read of a static array, however, the linear scan is simpler and has no recursive state to maintain.

## References

- [Official problem and constraints, LeetCode 53](https://leetcode.com/problems/maximum-subarray/)
- [Kotlin implementation](https://github.com/synchz/leetcode/blob/main/kotlin/0053-maximum-subarray.kt)
- [Python implementation](https://github.com/synchz/leetcode/blob/main/python/0053-maximum-subarray.py)
- [LeetCode solution library](https://synchz.github.io/leetcode/)
