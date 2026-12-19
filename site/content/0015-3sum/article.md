---
title: "LeetCode 15: 3Sum — Deriving the Sorting and Two-Pointer Solution"
cover: 3sum-cover.png
source: article.md
---

*By Prikshit Chaudhary · Medium · Top Interview 150 · Arrays, Sorting, Two Pointers*

![3Sum cover showing three selected values -1, -1 and 2 in a sorted array.](assets/3sum-cover.png)

In 3Sum, sorting changes what a failed comparison tells us. If three selected numbers add up to less than zero, we can discard an entire group of candidate pairs rather than testing each one individually. The other challenge is that different index combinations can produce the same triplet of values.

These two observations explain why a sorted array and two pointers are enough to solve the problem without a separate set of triplets.

## 1. Understand the problem

Given an integer array `nums`, find every distinct combination of three values that sums to zero. Each combination must use three different array positions. Repeated values are allowed within a triplet when the input contains enough occurrences, but repeated triplets are not allowed in the result.

```text
Input:  nums = [-1, 0, 1, 2, -1, -4]
Output: [[-1, -1, 2], [-1, 0, 1]]
```

The two occurrences of `-1` can both participate in `[-1, -1, 2]`. Choosing either occurrence alongside `0` and `1`, however, produces the same value triplet. Return it only once. Neither the order of the triplets nor the order of their values is prescribed.

The official constraints are:

- `3 <= nums.length <= 3000`
- `-100000 <= nums[i] <= 100000`

The upper bound on length matters. With 3,000 elements, enumerating every combination of three distinct positions would require 4,495,501,000 candidate checks. That is before deduplication.

## 2. Start with the direct solution

A straightforward implementation uses three nested loops over indices `i < j < k`. Whenever the sum is zero, sort those three values and insert the resulting tuple into a set. Sorting a triplet costs constant time because it always contains exactly three elements. A set prevents different index combinations from producing duplicate output.

This is a useful reference implementation for small test cases, but it checks Θ(n³) index combinations. Most of that work is repeated: for each fixed first element, it tests every pair of remaining elements without learning anything from a failed sum.

A better intermediate approach fixes `i` and applies a hash-based Two Sum search to the suffix. For each candidate value, look for its complement `-nums[i] - value` among previously seen suffix values. This gives expected O(n²) time with O(n) temporary hash storage, plus a set or another mechanism for unique output. Hash lookups are not guaranteed constant time in the worst case.

Can we retain the quadratic search while avoiding a hash table for the inner loop? Yes, if we arrange the input so comparisons tell us which candidates cannot work.

## 3. Reduce 3Sum to a sorted Two Sum problem

Sort `nums` in ascending order. Fix the first value at index `i`. We now need two later values satisfying:

```text
nums[left] + nums[right] = -nums[i]
```

Start with `left = i + 1` and `right = n - 1`. The pointers enclose the remaining search interval, and `i < left < right` guarantees three distinct positions whenever a sum is evaluated.

| State | What it represents |
|---|---|
| `nums` | The input, sorted in place |
| `i` | Fixed index of the smallest value in the current triplet |
| `left` | Smallest remaining candidate index for the second value |
| `right` | Largest remaining candidate index for the third value |
| `total` | Sum of the three currently selected values |
| `result` | Distinct triplets discovered so far |

The algorithm does not need the original indices because the output contains values, not positions. If a caller needs the original ordering afterward, sorting a copy would be necessary.

### Why each pointer movement is safe

Suppose `total = nums[i] + nums[left] + nums[right]`.

**When `total < 0`:** even the largest remaining right value is too small to complete the triplet with the current left value. Every smaller right value would make the sum no larger. Therefore, no pair using this left index can work inside the current interval. Increment `left`.

**When `total > 0`:** even the smallest remaining left value makes the sum too large with the current right value. Every larger left value would make the sum no smaller. Decrement `right`.

**When `total == 0`:** record the triplet, then move both pointers inward. With the anchor fixed, the current left value determines exactly one complementary right value. Keeping either value and finding another matching occurrence would only reproduce the same triplet. Skip adjacent duplicates of the values just consumed.

Notice that these are elimination rules, not guesses about which pointer is more promising. Sorting is what makes each elimination valid.

### Duplicate handling and early termination

There are two separate duplicate checks:

1. Skip an anchor if `i > 0` and `nums[i] == nums[i - 1]`. The earlier anchor had access to every suffix value available to the later one, and already found all distinct triplets starting with that value.
2. After recording a triplet, increment `left` and decrement `right`. Skip any repeated left value by comparing with `nums[left - 1]`, and any repeated right value by comparing with `nums[right + 1]`. Both checks must retain the `left < right` guard.

Do not skip repeated values indiscriminately before searching. A triplet such as `[-1, -1, 2]` requires two separate occurrences of the same number.

Finally, stop the outer loop when `nums[i] > 0`. Every later value is at least as large, so the sum of any three remaining values must be positive. The comparison is strictly greater than zero because `[0, 0, 0]` is valid.

## 4. Walk through an example with duplicates on both sides

Use an input that exercises more than the standard example:

```text
Input:  [2, -1, 3, -4, 0, -1, 2, 1, -1]
Sorted: [-4, -1, -1, -1, 0, 1, 2, 2, 3]
Index:    0   1   2   3  4  5  6  7  8
```

![Animated 3Sum flowchart showing the active branch, current indices, sum and accumulated result as the pointers move through the sorted array.](assets/3sum-flow.gif)

*Figure 1. Each comparison either removes a candidate index or records a new triplet. The duplicate checks run only after a match, except for the outer anchor check.*

The following table shows every evaluated sum. The pointers shown are their positions **before** the indicated action. Duplicate-skipping operations are included separately below.

| `i` | `left` | `right` | Values | `total` | Action |
|---:|---:|---:|---|---:|---|
| 0 | 1 | 8 | -4, -1, 3 | -2 | `left++` |
| 0 | 2 | 8 | -4, -1, 3 | -2 | `left++` |
| 0 | 3 | 8 | -4, -1, 3 | -2 | `left++` |
| 0 | 4 | 8 | -4, 0, 3 | -1 | `left++` |
| 0 | 5 | 8 | -4, 1, 3 | 0 | Record `[-4, 1, 3]`; move both |
| 0 | 6 | 7 | -4, 2, 2 | 0 | Record `[-4, 2, 2]`; move both |
| 1 | 2 | 8 | -1, -1, 3 | 1 | `right--` |
| 1 | 2 | 7 | -1, -1, 2 | 0 | Record `[-1, -1, 2]`; move both and skip duplicates |
| 1 | 4 | 5 | -1, 0, 1 | 0 | Record `[-1, 0, 1]`; move both |
| 4 | 5 | 8 | 0, 1, 3 | 4 | `right--` |
| 4 | 5 | 7 | 0, 1, 2 | 3 | `right--` |
| 4 | 5 | 6 | 0, 1, 2 | 3 | `right--` |

At `i = 1`, after finding `[-1, -1, 2]`, the initial inward movement gives `left = 3` and `right = 6`. What would happen if we evaluated that pair immediately? Its values are still `-1` and `2`, so we would record the same triplet again.

The left duplicate check advances index 3 to 4 because `nums[3] == nums[2]`. The right duplicate check moves index 6 to 5 because `nums[6] == nums[7]`. The next evaluated pair is `0` and `1`, producing a different triplet.

When `i` advances to 2 and 3, both anchors are skipped because they repeat `-1`. Anchor 4 is zero and is searched normally. At anchor 5, the value is positive, so the outer loop terminates.

```text
result = [[-4, 1, 3], [-4, 2, 2], [-1, -1, 2], [-1, 0, 1]]
```

## 5. Kotlin implementation

```kotlin
class Solution {
    fun threeSum(nums: IntArray): List<List<Int>> {
        nums.sort()
        val result = mutableListOf<List<Int>>()
        val n = nums.size
        for (i in 0 until n - 2) {
            if (i > 0 && nums[i] == nums[i - 1]) continue
            if (nums[i] > 0) break
            var left = i + 1
            var right = n - 1
            while (left < right) {
                val total = nums[i] + nums[left] + nums[right]
                if (total < 0) {
                    left++
                } else if (total > 0) {
                    right--
                } else {
                    result.add(listOf(nums[i], nums[left], nums[right]))
                    left++
                    right--
                    while (left < right && nums[left] == nums[left - 1]) left++
                    while (left < right && nums[right] == nums[right + 1]) right--
                }
            }
        }
        return result
    }
}
```

`nums.sort()` mutates the `IntArray`. The expression `0 until n - 2` visits indices from zero through `n - 3`, leaving room for two later positions. `listOf(nums[i], nums[left], nums[right])` captures the three integer values before either pointer moves. Kotlin's `Int` is safe here: the largest possible magnitude of `total` is 300,000, far below the signed 32-bit limit. For a generalized version accepting arbitrary 32-bit values, convert to `Long` before adding.

## 6. Python implementation

```python
class Solution:
    def threeSum(self, nums: list[int]) -> list[list[int]]:
        nums.sort()
        result = []
        n = len(nums)
        for i in range(n - 2):
            if i > 0 and nums[i] == nums[i - 1]:
                continue
            if nums[i] > 0:
                break
            left, right = i + 1, n - 1
            while left < right:
                total = nums[i] + nums[left] + nums[right]
                if total < 0:
                    left += 1
                elif total > 0:
                    right -= 1
                else:
                    result.append([nums[i], nums[left], nums[right]])
                    left += 1
                    right -= 1
                    while left < right and nums[left] == nums[left - 1]:
                        left += 1
                    while left < right and nums[right] == nums[right + 1]:
                        right -= 1
        return result
```

Python's `list.sort()` also modifies the original list. It returns `None`, so assigning its return value to `nums` would break the implementation. The list literal in `result.append(...)` creates a new triplet for each match. Python integers do not overflow at the fixed-width limits of Kotlin's `Int`, although the problem bounds make that distinction irrelevant here.

Both implementations intentionally use the same update order. First append the matching values, then move both pointers, then compare against the consumed neighbors. Changing that order can skip valid values or append duplicates.

## 7. Prove correctness

The proof has three parts: the inner search must find every valid value pair for an anchor, the outer loop must cover every possible smallest value, and neither loop may introduce duplicates.

### Inner-loop invariant

For a fixed anchor `i`, at the start of each iteration, every distinct complementary value pair not already emitted has a representative with indices `left <= j < k <= right`.

Initially, `left = i + 1` and `right = n - 1`, so every possible suffix pair is inside the interval.

If the current sum is negative, all pairs using the current `left` and any right candidate inside the interval have sums at most the current sum. None can be zero. Removing that left index preserves the invariant. The symmetric argument applies when the sum is positive: removing the current right index cannot eliminate an undiscovered solution.

If the sum is zero, the algorithm emits the current triplet. For the fixed anchor, any zero-sum pair involving the current left value must use the current right value, and vice versa. Removing both endpoints and adjacent repetitions of their values therefore removes only impossible pairs or copies of the triplet just emitted. The invariant remains true.

When `left >= right`, no pair of distinct indices remains in the interval. The invariant then implies that no undiscovered complementary value pair remains for this anchor.

### Outer-loop coverage

Consider any valid triplet in sorted value order `(a, b, c)`. Its smallest value `a` occurs at some index that has two later positions capable of representing `b` and `c`. The first occurrence of `a` also has access to those positions. The algorithm processes that first occurrence unless it is positive, which cannot happen in a zero-sum triplet whose smallest value is positive. The inner-loop invariant guarantees that `(b, c)` will be found for that anchor.

Skipping later occurrences of `a` does not remove a distinct triplet. Stopping at a positive anchor cannot remove one either.

### Uniqueness and termination

Each emitted triplet is sorted, uses three distinct positions, and has sum zero. For a fixed anchor, the duplicate skips ensure that a previously emitted pair of values cannot be emitted again. Across anchors, distinct anchor values give distinct smallest values, so no triplet can repeat across outer iterations.

Every inner iteration advances `left`, retreats `right`, or does both. Duplicate-skipping loops also move monotonically inward. The interval strictly shrinks until the pointers meet or cross. The outer index increases until the loop finishes or breaks. The algorithm therefore terminates and returns exactly the distinct zero-sum triplets.

## 8. Time and space complexity

Let `n` be the number of input elements and `k` the number of distinct output triplets.

Sorting costs O(n log n) time for the usual JVM primitive-array sorting and Python list-sorting implementations. For one anchor, the two pointers can move across the suffix at most O(n) times in total. The nested duplicate loops do not add another factor of `n`: they advance the same pointers, which never reverse direction within an anchor iteration.

Summing the suffix lengths over all anchors gives O(n²) work. Appending `k` triplets adds O(k) amortized work because each triplet has exactly three elements. Since any two values determine the third, `k = O(n²)`. The overall worst-case time is Θ(n²) for this algorithm. Early termination and duplicate-heavy inputs can make the scan much shorter; for example, an already sorted all-zero Python input takes linear time overall.

| Approach | Time | Auxiliary space (excluding output) |
|---|---|---|
| Three loops and deduplication set | Θ(n³) expected with hashing | O(k) for the set |
| Fixed anchor and hash-based Two Sum | O(n²) expected | O(n + k) with a global deduplication set |
| Sort and two pointers, Kotlin/JVM | Θ(n²) worst case overall | O(1) scan; sorting workspace depends on JVM implementation |
| Sort and two pointers, CPython | Θ(n²) worst case overall | O(n) worst case for Timsort temporary storage |

The pointer scan itself uses O(1) auxiliary space. Kotlin/JVM primitive-array sorting commonly uses a dual-pivot quicksort-based implementation; O(log n) stack space is a conventional estimate for the quicksort path, not a universal guarantee across JDK versions or adaptive sorting paths. CPython's Timsort may allocate linear temporary storage even though the list is sorted in place. An in-place API does not necessarily imply constant auxiliary memory.

The result requires Θ(k) space in either language, including the outer list and three-value inner lists. In Kotlin, generic `List<Int>` also involves boxed integer representations; this affects constant factors, not the asymptotic bound. Copying the input to preserve its order would add O(n) auxiliary space.

## 9. Edge cases and common mistakes

| Input | Expected distinct triplets | What it checks |
|---|---|---|
| `[0, 1, 1]` | `[]` | No zero-sum combination |
| `[0, 0, 0]` | `[[0, 0, 0]]` | Exactly three equal values |
| `[0, 0, 0, 0]` | `[[0, 0, 0]]` | Duplicate output prevention |
| `[-2, 0, 0, 2, 2]` | `[[-2, 0, 2]]` | Repeated complementary values |
| `[1, 2, 3]` | `[]` | Positive anchor termination |
| `[-3, -2, -1]` | `[]` | All-negative input |
| `[-100000, 0, 100000]` | `[[-100000, 0, 100000]]` | Constraint boundaries |

A common mistake is to use `nums[i] >= 0` for early termination. That loses the all-zero triplet. Another is to move `right` when the sum is negative. For a fixed left value, doing so only decreases or preserves an already insufficient sum, and can discard a valid solution involving a larger left value. The direction of movement must follow the sorted order.

Also avoid replacing the array with a set of distinct values before searching. That destroys multiplicity and makes valid triplets such as `[-1, -1, 2]` and `[0, 0, 0]` impossible to represent.

## 10. When to reuse this pattern

The useful signal is not simply that a problem contains three numbers. Look for a fixed element that reduces the remaining search to a pair problem, an ordering that makes comparisons monotonic, and a result that does not require preserving original positions.

For 3Sum Closest, the same sorted scan can update a best-distance candidate before moving a pointer, but the exact-zero deduplication and stopping logic must be reconsidered. For 4Sum, fixing two anchors reduces the remainder to a two-pointer search; the usual extension takes O(n³) time and needs careful duplicate handling and wider arithmetic where bounds require it.

If an interviewer asks whether the array can remain unchanged, explain the trade-off: sorting a copy preserves the caller's data for O(n) extra space. A hash-based approach avoids sorting but needs additional bookkeeping for uniqueness. The appropriate choice depends on the output contract, not just the headline time complexity.

## References and source code

- [LeetCode 15: 3Sum](https://leetcode.com/problems/3sum/), original problem and constraints.
- [Kotlin implementation](https://github.com/synchz/leetcode/blob/main/kotlin/0015-3sum.kt)
- [Python implementation](https://github.com/synchz/leetcode/blob/main/python/0015-3sum.py)

The diagrams illustrate the supplied algorithm's execution; they are not performance benchmarks.
