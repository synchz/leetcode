---
title: "LeetCode 918: Maximum Sum Circular Subarray with two Kadane states"
cover: lc918-cover.png
source: article.md
---

The maximum subarray of `[5, -3, 5]` has a sum of 7 if you treat it as a regular array. Connect the last element to the first, and the answer becomes 10.

The useful observation is that a subarray crossing the boundary leaves a contiguous segment behind. If we minimize the sum of that excluded segment, we maximize the sum of the elements we keep.

## Understand the boundary

LeetCode 918 is a Medium problem in the Top Interview 150 collection. Given an integer array `nums` of length `n`, find the greatest sum among contiguous, nonempty segments when the array is treated as a ring.

You can start at any index, move forward, and continue from index 0 after index `n - 1`. You cannot use an index twice, so the segment length must be between 1 and `n`.

For the input `[5, -3, 5]`, the best segment starts at index 2 and continues to index 0. It contains two distinct elements, both equal to 5.

```text
Input:  nums = [5, -3, 5]
Output: 10
```

The [official problem](https://leetcode.com/problems/maximum-sum-circular-subarray/) allows `1 <= n <= 30,000` and values from `-30,000` to `30,000`, inclusive. The array is never empty.

## What the straightforward approach repeats

Start at every index and extend a running sum one element at a time, stopping after `n` elements.

```text
best = nums[0]

for start in 0 .. n-1:
    running = 0
    for length in 1 .. n:
        running += nums[(start + length - 1) % n]
        best = max(best, running)
```

This visits every permitted start and length, including segments that wrap around. It also handles an array of negative values because the initial answer is an actual element.

The problem is the amount of repeated work. Adjacent starting positions explore many of the same elements. Even with an incrementally maintained sum, there are exactly `n * n` iterations. At the upper bound of 30,000 elements, that is 900 million iterations.

Duplicating the array and running ordinary Kadane's algorithm is tempting, but it does not enforce the length restriction. For example, ordinary Kadane on `[5, 5]` formed by duplicating `[5]` would return 10, reusing the only original index. The correct result is 5.

## Split the answer into two shapes

Every allowed segment either lies inside the original array or crosses the boundary.

For the first shape, ordinary Kadane's algorithm gives the best nonempty linear segment. Call its sum `best`.

For the second shape, a proper segment crossing the boundary includes a suffix and a prefix. The part between them is an excluded contiguous segment. Its sum is subtracted from the total array sum.

```text
total = 5 + (-3) + 5 = 7
worst = -3
total - worst = 10
```

If we remove a segment with the smallest possible sum, the remaining elements have the greatest possible complementary sum. We can find that minimum with a second Kadane recurrence.

There is an important qualification: removing the entire array would leave no elements. We will handle that case before choosing the answer.

## Maintain both Kadane states in one scan

At each element, a contiguous segment ending there has two choices. It can start at the current element, or it can extend a segment ending at the preceding element.

For the maximum sum ending at the current index:

```text
curMax = max(x, curMax + x)
best = max(best, curMax)
```

For the minimum sum ending at that index, apply the same argument with the comparison reversed:

```text
curMin = min(x, curMin + x)
worst = min(worst, curMin)
```

The full prefix sum is maintained separately. None of these variables needs an array of previous states.

| Variable (Kotlin) | What it stores after processing x |
| --- | --- |
| total | Sum of every element visited |
| curMax | Maximum sum of a nonempty segment ending at x |
| best | Maximum segment sum anywhere in the processed prefix |
| curMin | Minimum sum of a nonempty segment ending at x |
| worst | Minimum segment sum anywhere in the processed prefix |

Initialize `total`, `curMax` and `curMin` to zero. The first iteration then sets the ending states to the first value. Initialize `best` and `worst` to `nums[0]`, so an empty segment is never recorded as an answer.

Each new ending state must be calculated before updating its corresponding global extreme. The maximum and minimum tracks are independent, so they can share the same loop.

## Walk through [5, -3, 5]

Initially the total and both ending states are zero, while `best` and `worst` are 5.

| Index | x | total | curMax | best | curMin | worst |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 5 | 5 | 5 | 5 | 5 | 5 |
| 1 | -3 | 2 | 2 | 5 | -3 | -3 |
| 2 | 5 | 7 | 7 | 7 | 2 | -3 |

At index 1, the maximum ending sum extends the previous segment: `max(-3, 5 - 3) = 2`. The minimum ending sum starts over: `min(-3, 5 - 3) = -3`.

Before processing the last 5, predict what happens to `curMin`. Does it start a new segment with sum 5, or extend the previous minimum?

It extends the previous segment because `-3 + 5 = 2` is smaller than 5. The global minimum remains -3, even though the minimum ending at index 2 is now 2. This difference between the ending state and the global state is essential.

![Animated flowchart of both Kadane states for [5, -3, 5], showing each updated value and the final comparison of 7 versus 10.](assets/lc918-dual-kadane-flow.gif)

*The maximum and minimum recurrences visit the same three elements. The excluded middle element has sum -3, leaving a circular sum of 10.*

After the scan:

```text
best          = 7
total - worst = 7 - (-3) = 10
answer        = max(7, 10) = 10
```

The winning segment visits index 2 first and then index 0, so the same original index is never counted twice.

## Why an all-negative array needs a guard

Take `[-3, -2, -3]`. The best linear segment is `[-2]`, with sum -2. The minimum segment is the entire array, with sum -8.

The total is also -8, so `total - worst` becomes 0. That value would represent an empty complement and is illegal.

The condition `best < 0` means that every element is strictly negative. Any segment containing multiple elements is then smaller than at least one of its individual elements. The answer is simply `best`.

Use `best < 0` rather than checking whether the complementary sum is zero. A zero can be a legitimate answer, as in `[-2, 0, -3]`.

If `best == 0`, returning 0 is valid because a nonempty linear segment already attains it. Even if the minimum segment is the whole array, the invalid zero complement cannot increase the answer.

## Kotlin implementation

```kotlin
// 918. Maximum Sum Circular Subarray
// https://leetcode.com/problems/maximum-sum-circular-subarray/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Run Kadane once for the best normal subarray and once for the smallest one.
//   A wrapping subarray is the total minus the smallest subarray in the middle.
//   If every number is negative that would leave an empty subarray, so return
//   the normal Kadane maximum instead.
//
// Complexity: O(n) time, O(1) space

class Solution {
    fun maxSubarraySumCircular(nums: IntArray): Int {
        var total = 0
        var curMax = 0
        var curMin = 0
        var best = nums[0]
        var worst = nums[0]
        for (x in nums) {
            total += x
            curMax = maxOf(x, curMax + x)
            best = maxOf(best, curMax)
            curMin = minOf(x, curMin + x)
            worst = minOf(worst, curMin)
        }
        if (best < 0) return best
        return maxOf(best, total - worst)
    }
}
```

The Kotlin implementation uses `IntArray`, avoiding boxing for the input elements. The five scalar integers are enough to maintain both recurrences.

All intermediate sums fit into Kotlin's signed 32-bit `Int` under the published limits. Any segment or prefix contains at most 30,000 values of magnitude at most 30,000, giving an absolute sum no greater than 900,000,000. The final subtraction is also safe: it represents the sum of the complement of an actual minimum segment, or zero if that segment is the whole array. With larger bounds, switch these accumulators to `Long`.

[View the Kotlin solution on GitHub](https://github.com/synchz/leetcode/blob/main/kotlin/0918-maximum-sum-circular-subarray.kt).

## Python implementation

```python
# 918. Maximum Sum Circular Subarray
# https://leetcode.com/problems/maximum-sum-circular-subarray/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Run Kadane once for the best normal subarray and once for the smallest one.
#   A wrapping subarray is the total minus the smallest subarray in the middle.
#   If every number is negative that would leave an empty subarray, so return
#   the normal Kadane maximum instead.
#
# Complexity: O(n) time, O(1) space

class Solution:
    def maxSubarraySumCircular(self, nums: list[int]) -> int:
        total = cur_max = cur_min = 0
        best = worst = nums[0]
        for x in nums:
            total += x
            cur_max = max(x, cur_max + x)
            best = max(best, cur_max)
            cur_min = min(x, cur_min + x)
            worst = min(worst, cur_min)
        if best < 0:
            return best
        return max(best, total - worst)
```

Python's `cur_max` and `cur_min` represent the same states as Kotlin's `curMax` and `curMin`. The initialization uses chained assignment to bind immutable integers; subsequent assignments update each variable independently.

The built-in `max` and `min` compare two values at a time. No slices, reversed copies, or secondary arrays are created. Python integers are arbitrary precision, although the problem's bounds keep these values small.

[View the Python solution on GitHub](https://github.com/synchz/leetcode/blob/main/python/0918-maximum-sum-circular-subarray.py).

## Why the algorithm is correct

First, consider any nonempty linear segment ending at index `i`. If its length is one, its sum is `nums[i]`. Otherwise, removing the last element leaves a nonempty linear segment ending at `i - 1`.

By induction on the index, taking the greater of starting and extending calculates the greatest possible ending sum. Taking the smaller calculates the least possible ending sum. The base case is the first element, when both ending sums equal that element.

After updating the global extrema, `best` and `worst` respectively contain the largest and smallest sums among every nonempty linear segment in the processed prefix. The running total equals the sum of the prefix. These invariants hold through the last iteration.

Now consider the ring. A segment that covers the whole ring has sum `total` and is already covered by the linear candidate. A proper wrapping segment has a nonempty linear complement. Its sum is `total - excludedSum`, which is at most `total - worst`.

If a minimum segment is proper, its complement is a valid circular segment, even when that complement is linear because the excluded segment reaches an endpoint. In this case, the candidate `total - worst` is attainable. Together with `best`, the comparison covers every possible answer.

If a minimum segment is the entire array, its complement is empty and the candidate is zero. When `best >= 0`, that zero cannot beat the valid linear candidate. When `best < 0`, all elements are negative, and the guard returns the greatest single element instead.

The loop processes exactly `n` elements and stops. It returns the maximum valid sum in either case.

## Time and space complexity

Let `n` be the number of elements in the input array.

| Approach | Worst-case time | Auxiliary space |
| --- | --- | --- |
| Enumerate starts and lengths | O(n²) | O(1) |
| Dual Kadane recurrence | O(n) | O(1) |

The enumeration visits `n` lengths at each of `n` starts. It needs only a running sum, counters, and one answer.

The optimized method makes one pass. Each iteration does a fixed number of additions, comparisons and assignments, with no sorting, copying, recursion or hashing. Its running time is linear even for all-negative arrays because the guard comes after the scan. Five accumulators and the iteration state use constant auxiliary space under the problem's bounded integer model.

The input storage is excluded from auxiliary space. The result is one integer, which takes constant output space.

## Edge cases worth checking

| Input | Expected | Why |
| --- | ---: | --- |
| [1, -2, 3, -2] | 3 | The best segment is linear |
| [5, -3, 5] | 10 | The best segment wraps |
| [-3, -2, -3] | -2 | Empty complement must not win |
| [-2, 0, -3] | 0 | A nonempty zero segment is valid |
| [5] | 5 | One index may be used only once |
| [-5] | -5 | Single negative element |
| [0, 0] | 0 | Ties and a valid zero sum |
| [2, 3, 4] | 9 | The entire ring is allowed |
| [30000 repeated 30000 times] | 900000000 | Upper bound on the sum |

One mistake is to initialize `best` to zero. An input such as `[-5]` would lose its negative maximum. Another is to subtract `curMin` rather than `worst` from the total. The segment with the smallest sum can finish before the final element, as it does in the walkthrough.

For a sum-only problem I prefer the dual Kadane method over a doubled array and a monotonic queue. There is less state to track, and the complement gives a direct correctness argument. A monotonic queue becomes useful when the interviewer adds a maximum allowed segment length smaller than `n`. In that version, prefix sums and a bounded set of candidate starts let you enforce the new length constraint.

If the requirement changes to returning the segment itself, the same recurrences can track starting positions and the endpoints of each global extreme. The winning complement can then be represented by its start and length, or by a suffix and prefix. Materializing the elements would require additional output space proportional to their count.

## References

- [LeetCode 918: Maximum Sum Circular Subarray](https://leetcode.com/problems/maximum-sum-circular-subarray/)
- [Kotlin source](https://github.com/synchz/leetcode/blob/main/kotlin/0918-maximum-sum-circular-subarray.kt)
- [Python source](https://github.com/synchz/leetcode/blob/main/python/0918-maximum-sum-circular-subarray.py)
