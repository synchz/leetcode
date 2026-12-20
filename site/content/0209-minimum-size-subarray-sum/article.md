---
title: "LeetCode 209: Minimum Size Subarray Sum"
cover: lc209-cover.png
source: article.md
---

**Medium · Top Interview 150 · Sliding Window · O(n) time and O(1) auxiliary space**

Given an array of positive integers, find the shortest contiguous subarray whose sum is at least `target`. Return `0` when no such subarray exists.

![LeetCode 209 cover: Minimum Size Subarray Sum](assets/lc209-cover.png)

The important constraint is that every number is positive. That gives the window a useful property: extending it to the right cannot decrease its sum, and removing an element from the left cannot increase its sum. We can use that monotonic behavior to move each pointer in one direction and solve the problem in linear time.

## Problem statement and constraints

For example:

```text
target = 7
nums = [2, 3, 1, 2, 4, 3]
Output: 2
```

The subarray `[4, 3]` has sum `7` and length `2`. No one-element subarray reaches the target, so length `2` is minimal.

The official constraints are:

- `1 <= target <= 10^9`
- `1 <= nums.length <= 10^5`
- `1 <= nums[i] <= 10^4`

The subarray must be contiguous. We cannot choose values from separate positions and treat them as one candidate. The comparison is `sum >= target`, not `sum > target`.

## Why checking every subarray is expensive

A direct solution chooses every starting index, extends the end index, and accumulates values until the sum reaches the target. Since the values are positive, it can stop extending that particular start as soon as the threshold is reached.

There are still O(n²) possible start and end pairs in the worst case. With up to 100,000 values, that is too much repeated work.

The repeated work is the overlap between adjacent candidates. If one window starts at index `i` and the next starts at `i + 1`, most of their values are shared. Recalculating each sum throws away that overlap.

## The sliding-window observation

Maintain a window from `left` through `right`, inclusive, and a running `sum` for exactly those elements. The loop follows two rules:

1. Move `right` from left to right, adding each new value once.
2. Whenever `sum >= target`, record the current length, remove `nums[left]`, and advance `left`. Keep shrinking while the window still qualifies.

The second rule is the key to finding a minimum. A qualifying window is not necessarily the shortest window ending at `right`. Removing its leftmost value may leave the sum at or above the target, producing a shorter candidate with the same right boundary. We must keep removing values until the window no longer qualifies.

Because every `nums[i]` is positive, removing the leftmost value strictly reduces the sum. Once the sum falls below the target, removing more values cannot make this same right boundary qualify again. The next chance to reach the target comes from extending `right`.

### What each variable stores

| Variable | Meaning |
|---|---|
| `left` | Index of the first element currently in the window |
| `right` | Index of the newest element added to the window |
| `sum` / `total` | Sum of all values from `left` through `right` |
| `best` | Smallest qualifying window length seen so far |

The window length is `right - left + 1`, because both endpoints are included.

## Walk through the example

Use `target = 7` and `nums = [2, 3, 1, 2, 4, 3]`.

The right pointer adds values until the window qualifies. The left pointer then removes values one at a time, updating the best length before each removal.

| Operation | Window | Sum | Best |
|---|---|---:|---:|
| Add index 0, value 2 | `[2]` | 2 | — |
| Add index 1, value 3 | `[2, 3]` | 5 | — |
| Add index 2, value 1 | `[2, 3, 1]` | 6 | — |
| Add index 3, value 2 | `[2, 3, 1, 2]` | 8 | 4 |
| Remove left value 2 | `[3, 1, 2]` | 6 | 4 |
| Add index 4, value 4 | `[3, 1, 2, 4]` | 10 | 4 |
| Remove left value 3 | `[1, 2, 4]` | 7 | 3 |
| Remove left value 1 | `[2, 4]` | 6 | 3 |
| Add index 5, value 3 | `[2, 4, 3]` | 9 | 3 |
| Remove left value 2 | `[4, 3]` | 7 | 2 |
| Remove left value 4 | `[3]` | 3 | 2 |

At the last qualifying window, `[4, 3]` reaches the target with length `2`. Removing `4` makes the sum `3`, so shrinking stops. The scan has no more values to add, and the best answer remains `2`.

![Animated sliding-window trace for LeetCode 209](assets/lc209-operation-flow.gif)

*The animation follows the right expansion and every left shrink. The highlighted window, running sum and best length all use the same example as the code.*

## Kotlin solution

The Kotlin implementation uses `Int.MAX_VALUE` as the initial sentinel. If the sentinel is unchanged after the scan, no qualifying window was found.

```kotlin
// 209. Minimum Size Subarray Sum
// [https://leetcode.com/problems/minimum-size-subarray-sum/](https://leetcode.com/problems/minimum-size-subarray-sum/)
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Keep a sliding window with a running sum. Grow it to the right, and
//   while the sum is at least the target, record the window length and
//   shrink it from the left. The smallest recorded length is the answer.
//
// Complexity: time O(n), space O(1)

class Solution {
    fun minSubArrayLen(target: Int, nums: IntArray): Int {
        var left = 0
        var sum = 0
        var best = Int.MAX_VALUE
        for (right in nums.indices) {
            sum += nums[right]
            while (sum >= target) {
                best = minOf(best, right - left + 1)
                sum -= nums[left]
                left++
            }
        }
        return if (best == Int.MAX_VALUE) 0 else best
    }
}
```

`for (right in nums.indices)` adds every array element exactly once. The inner `while` is not an extra scan over the full array for each `right`: it advances `left`, and `left` never moves backward.

The update order matters. First compare the current qualifying window with `best`. Then subtract `nums[left]`, and only then increment `left`. This keeps `sum` synchronized with the new window. Moving `left` before subtracting would leave the running sum inconsistent with the indexes.

The maximum possible sum is `10^5 * 10^4 = 10^9`, which fits in a signed 32-bit integer. Therefore Kotlin `Int` is sufficient under the stated constraints.

## Python solution

Python uses `len(nums) + 1` as a sentinel. A valid non-empty subarray cannot be longer than `len(nums)`, so the sentinel cannot be confused with a valid answer.

```python
# 209. Minimum Size Subarray Sum
# [https://leetcode.com/problems/minimum-size-subarray-sum/](https://leetcode.com/problems/minimum-size-subarray-sum/)
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Keep a sliding window with a running sum. Grow it to the right, and
#   while the sum is at least the target, record the window length and
#   shrink it from the left. The smallest recorded length is the answer.
#
# Complexity: time O(n), space O(1)

from typing import List

class Solution:
    def minSubArrayLen(self, target: int, nums: List[int]) -> int:
        left = 0
        total = 0
        best = len(nums) + 1
        for right in range(len(nums)):
            total += nums[right]
            while total >= target:
                best = min(best, right - left + 1)
                total -= nums[left]
                left += 1
        return 0 if best == len(nums) + 1 else best
```

The Python code uses `total` where the Kotlin code uses `sum`. The logic and update order are the same. Python integers also avoid fixed-width overflow, although the problem constraints already keep the maximum sum within the Kotlin `Int` range.

## Why the algorithm is correct

We can establish correctness from the behavior of the window and the order in which candidates are recorded.

**1. The running sum always describes the current window.** Initially, the window is empty and the sum is zero. Each right expansion adds exactly the newly included value. Each left shrink subtracts exactly the value being removed. Therefore, after every update, the running sum equals the sum of the elements between `left` and `right`.

**2. Every possible optimal window is considered or improved by a recorded window.** Fix a right endpoint `r`. The algorithm adds `nums[r]`, then repeatedly removes the leftmost value while the window sum is at least the target. The first qualifying window at this endpoint is the largest qualifying window ending at `r`. Each shrink produces the next shorter suffix ending at `r`. Because all values are positive, once a shrink makes the sum smaller than the target, every further shrink at this same endpoint would also fail. Thus, the loop records every qualifying suffix ending at `r`, including the shortest one.

**3. The global minimum is retained.** Every qualifying window ending at every right endpoint is examined during that endpoint's shrink loop. `best` is updated with the minimum of its previous value and the current qualifying length. It therefore stores the shortest qualifying window seen across the complete scan.

If `best` is still the sentinel, no window ever reached the target, so returning `0` matches the required behavior. Otherwise, `best` is the minimum valid length.

## Complexity analysis

Let `n` be `nums.length`.

- **Time: O(n).** The right pointer advances exactly `n` times. The left pointer also advances at most `n` times because it never moves backward and cannot pass the right boundary. Although there is a nested `while`, its total number of iterations across the whole algorithm is at most `n`. Each iteration performs constant-time arithmetic and comparisons.
- **Auxiliary space: O(1).** The algorithm stores a fixed number of indexes, sums and a best-length value. It does not allocate a prefix-sum array or another collection. The input array is not counted as auxiliary space.

This is an amortized argument over the full scan: each element enters the window once and leaves it at most once.

## Edge cases worth checking

| Input | Expected | Reason |
|---|---:|---|
| `target = 7`, `nums = [2,3,1,2,4,3]` | `2` | The shortest window is `[4,3]`. |
| `target = 4`, `nums = [1,4,4]` | `1` | A single value can meet the target. |
| `target = 11`, `nums = [1,1,1,1,1,1,1,1]` | `0` | The total sum never reaches the target. |
| `target = 5`, `nums = [5]` | `1` | The only element meets the target exactly. |
| `target = 10`, `nums = [1,2,3,4]` | `4` | Only the full array qualifies. |
| `target = 8`, `nums = [8,1,1]` | `1` | The first element is already sufficient. |

The exact-match cases are useful because they catch an incorrect `sum > target` condition. The no-solution case checks that the sentinel is converted to `0` rather than returned as an answer.

## Why positivity is essential

This sliding-window method depends on every value being positive. If negative numbers were allowed, removing a value from the left could increase the sum, and adding a value to the right could decrease it. The current rule for deciding when to stop shrinking would no longer be valid.

For arrays that can contain negative values, a different approach is needed. A prefix-sum array combined with a monotonic deque can solve the shortest-subarray-at-least-target variant in O(n) time, but it maintains a different invariant and is not a drop-in replacement for this loop.

## The O(n log n) follow-up

The problem also asks whether an O(n log n) solution is possible. One option is prefix sums plus binary search.

Build `prefix` where `prefix[k]` is the sum of the first `k` elements, with `prefix[0] = 0`. For a start index `i`, a subarray ending before prefix position `j` qualifies when:

```text
prefix[j] - prefix[i] >= target
```

Rearrange it:

```text
prefix[j] >= prefix[i] + target
```

Since every input value is positive, the prefix-sum array is strictly increasing. Binary search can find the first `j` that reaches this threshold. Repeat for every start index and minimize `j - i`. Building the prefix array takes O(n), and `n` binary searches take O(n log n) time with O(n) extra space.

This alternative is useful when the task naturally asks for many searches over a monotonic prefix structure. For this single minimum-window query, the two-pointer solution avoids both the extra array and the logarithmic factor.

## Common mistakes

- **Using `if` instead of `while`.** One removal may leave the sum above the target. Continue shrinking until the current window is no longer valid.
- **Recording after removing the left value.** The candidate length must be measured before the element leaves the window.
- **Forgetting the inclusive endpoint.** The length is `right - left + 1`, not `right - left`.
- **Using `>` instead of `>=`.** A window whose sum equals the target is valid.
- **Applying the same logic to negative values.** The monotonic behavior that makes this window safe would be gone.
- **Recomputing the window sum.** Add and subtract only the values crossing the boundaries. Re-summing the window would bring back repeated work.

## Interview takeaway

When a problem asks for a shortest contiguous range whose sum reaches a threshold, check whether all values are positive. If they are, ask whether extending one boundary and shrinking the other moves the sum in predictable directions. That property often turns a quadratic search into a linear sliding window.

The useful detail in this problem is the inner `while`: it enumerates the qualifying suffixes for the current right endpoint, from longest to shortest, and stops at the first invalid one. Since each pointer only moves forward, the nested loops still perform O(n) total work.

## References and verified implementations

- [LeetCode 209: Minimum Size Subarray Sum](https://leetcode.com/problems/minimum-size-subarray-sum/)
- [Kotlin implementation in synchz/leetcode](https://github.com/synchz/leetcode/blob/main/kotlin/0209-minimum-size-subarray-sum.kt)
- [Python implementation in synchz/leetcode](https://github.com/synchz/leetcode/blob/main/python/0209-minimum-size-subarray-sum.py)

The Kotlin and Python files were read from the repository before preparing this article. The implementations in this article follow those files.
