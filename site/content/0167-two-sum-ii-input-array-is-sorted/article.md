---
title: "LeetCode 167: Two Sum II, Use the Sorted Order to Eliminate Pairs"
cover: cover.png
source: article.md
---

**Medium · Top Interview 150 · Two pointers**

![Cover: Two Sum II, Use the Sorted Order to Eliminate Pairs](assets/cover.png)

A sorted array changes the search. Instead of checking every pair or storing complements in a hash map, start at both ends and use the order to rule out an entire set of candidates after each comparison.

The important part is not the pointer movement itself. It is knowing why moving one pointer cannot skip the answer.

## Problem statement

Given a non-decreasing, 1-indexed integer array `numbers` and an integer `target`, return the two distinct indices whose values sum to `target`. The first index must be smaller than the second. The problem guarantees exactly one valid pair and requires constant extra space.

For example:

```text
Input:  numbers = [2, 7, 11, 15], target = 9
Output: [1, 2]
```

The values `2` and `7` add to `9`, and the returned positions are 1-based.

The constraints that shape the solution are:

- `2 <= numbers.length <= 3 * 10^4`
- `-1000 <= numbers[i] <= 1000`
- `numbers` is sorted in non-decreasing order.
- `-1000 <= target <= 1000`
- Exactly one solution exists, and an element cannot be used twice.
- The algorithm must use `O(1)` extra space.

The sorted order and the space requirement are the decisive clues. A hash map can find complements in linear time, but it needs linear additional storage. The two-pointer method meets both requirements.

## Start with the simplest approach

A direct solution checks every pair `(i, j)` where `i < j`:

```text
for i from 0 to n - 2:
    for j from i + 1 to n - 1:
        if numbers[i] + numbers[j] == target:
            return [i + 1, j + 1]
```

It is easy to reason about, uses constant extra space, and eventually finds the answer. However, it can inspect close to `n * (n - 1) / 2` pairs. That is `O(n^2)` time.

A hash map improves the time to `O(n)` on average by remembering previously seen values and their indices. It also uses `O(n)` extra space, which conflicts with the problem requirement. The array already provides useful information, so storing another representation is unnecessary.

## Derive the two-pointer search

Set `left` to the first index and `right` to the last index. These positions give the smallest and largest remaining values because the array is sorted.

Calculate:

```text
sum = numbers[left] + numbers[right]
```

There are only three outcomes.

1. **The sum equals the target.** The two positions are the answer. Return their indices after adding one.
2. **The sum is smaller than the target.** Move `left` one position right.
3. **The sum is larger than the target.** Move `right` one position left.

Why can each move discard candidates safely?

### When the sum is too small

Suppose `numbers[left] + numbers[right] < target`.

`numbers[right]` is the largest value still under consideration. Pairing it with any index from `left` through `right - 1` cannot produce a larger sum than the current pair, because those values are no greater than `numbers[right]` and the left value is fixed at `numbers[left]` or larger only if we change it. More directly, for the current `left`, every candidate partner at or before `right` is at most `numbers[right]`. Since even the largest partner is insufficient, `numbers[left]` cannot be part of a valid pair with any remaining right-side candidate.

Discard that left value by incrementing `left`.

### When the sum is too large

Suppose `numbers[left] + numbers[right] > target`.

`numbers[left]` is the smallest remaining value. Pairing it with any index from `left + 1` through `right` produces a sum at least as large as the current pair. If even the smallest available left value makes the sum too large with `numbers[right]`, then `numbers[right]` cannot be part of a valid pair with any remaining left-side candidate.

Discard that right value by decrementing `right`.

Each comparison removes one index from the candidate range. No discarded index can belong to the answer, so the search preserves the unique valid pair until it is found.

## Walk through the pointers

Use `numbers = [2, 7, 11, 15]` and `target = 9`.

![Two Sum II pointer walkthrough: the left and right pointers converge as invalid endpoints are eliminated](assets/two-sum-ii-walkthrough.gif)

| Step | `left` | `right` | Values | Sum | Decision |
|---:|---:|---:|---|---:|---|
| 1 | 0 | 3 | `2 + 15` | 17 | Too large. Decrement `right`. |
| 2 | 0 | 2 | `2 + 11` | 13 | Too large. Decrement `right`. |
| 3 | 0 | 1 | `2 + 7` | 9 | Match. Return `[1, 2]`. |

At the first comparison, `15` is too large even when paired with the smallest available value, `2`. Therefore, `15` cannot participate in a valid pair. The next comparison proves the same for `11`. The remaining pair matches the target.

Notice that the algorithm does not move both pointers after a comparison. It moves only the endpoint that the sorted-order argument has ruled out. Moving both would discard candidates without proving they are invalid.

## The invariant and correctness argument

At the start of every iteration, if the solution has not already been returned, the unique valid pair is contained in the inclusive range from `left` to `right`.

Initially, `left = 0` and `right = n - 1`, so the invariant holds because every array position is in the candidate range.

For an iteration:

- If the sum equals `target`, the algorithm returns two distinct positions because the loop condition requires `left < right`.
- If the sum is smaller, the current left value cannot pair with any remaining value at or before `right`. Incrementing `left` therefore preserves the invariant.
- If the sum is larger, the current right value cannot pair with any remaining value at or after `left`. Decrementing `right` therefore preserves the invariant.

The loop stops when the pointers meet. At that point, fewer than two candidate positions remain, so no valid pair can exist inside the range. The problem guarantees a solution, and the invariant says that solution must remain in the range. Therefore, under the problem guarantee, the loop returns before the pointers meet.

The fallback empty array in both supplied implementations is defensive behavior for inputs outside the stated guarantee. It does not change the proof for valid problem inputs.

## Kotlin implementation

File: [`kotlin/0167-two-sum-ii-input-array-is-sorted.kt`](https://github.com/synchz/leetcode/blob/main/kotlin/0167-two-sum-ii-input-array-is-sorted.kt)

```kotlin
// 167. Two Sum II - Input Array Is Sorted
// https://leetcode.com/problems/two-sum-ii-input-array-is-sorted/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Start one pointer at each end of the sorted array. If the pair sums to
//   less than the target move the left pointer up, if more move the right
//   pointer down, until the pair matches.
//
// Complexity: time O(n), space O(1)

class Solution {
    fun twoSum(numbers: IntArray, target: Int): IntArray {
        var left = 0
        var right = numbers.size - 1
        while (left < right) {
            val sum = numbers[left] + numbers[right]
            if (sum == target) return intArrayOf(left + 1, right + 1)
            if (sum < target) left++ else right--
        }
        return intArrayOf()
    }
}
```

`left` and `right` are zero-based array offsets. The return statement adds one to each because the problem asks for 1-based positions. The `while (left < right)` condition prevents the same element from being used twice.

Kotlin uses `IntArray` for the input and output, avoiding boxed integer collections. The `sum` is an `Int`. That is safe under the stated bounds because each value is between `-1000` and `1000`, so the pair sum is between `-2000` and `2000`.

## Python implementation

File: [`python/0167-two-sum-ii-input-array-is-sorted.py`](https://github.com/synchz/leetcode/blob/main/python/0167-two-sum-ii-input-array-is-sorted.py)

```python
# 167. Two Sum II - Input Array Is Sorted
# https://leetcode.com/problems/two-sum-ii-input-array-is-sorted/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Start one pointer at each end of the sorted array. If the pair sums to
#   less than the target move the left pointer up, if more move the right
#   pointer down, until the pair matches.
#
# Complexity: time O(n), space O(1)

class Solution:
    def twoSum(self, numbers: List[int], target: int) -> List[int]:
        left, right = 0, len(numbers) - 1
        while left < right:
            total = numbers[left] + numbers[right]
            if total == target:
                return [left + 1, right + 1]
            if total < target:
                left += 1
            else:
                right -= 1
        return []
```

The Python implementation follows the same decisions and update order. `left, right = 0, len(numbers) - 1` initializes both ends in one assignment. The returned list is also converted to 1-based indexing.

The snippet uses the judge-provided `List` type. In a standalone Python module, add `from typing import List` before the class definition.

## Complexity analysis

Let `n` be the number of elements in `numbers`.

**Time: `O(n)`.** Each loop iteration moves either `left` one position right or `right` one position left. Neither pointer ever moves backward, and the distance between them starts at `n - 1`. There can be at most `n - 1` iterations. Each iteration performs a constant number of array reads, an addition, comparisons and one pointer update. Total time is linear.

**Auxiliary space: `O(1)`.** The algorithm stores only two indices and one sum. It does not allocate a hash map, copy the array, sort the input or use recursion. The returned two-element array/list is output storage, not auxiliary working space.

For comparison:

| Approach | Time | Auxiliary space | Uses sorted order? |
|---|---:|---:|---|
| Check every pair | `O(n^2)` | `O(1)` | No |
| Hash map | `O(n)` average | `O(n)` | No |
| Binary search for each complement | `O(n log n)` | `O(1)` | Yes |
| Two pointers | `O(n)` | `O(1)` | Yes |

The two-pointer approach is the best fit for the stated constraints because it meets both the linear-time target and constant-space requirement.

## Edge cases worth checking

| Input | Target | Output | What it checks |
|---|---:|---|---|
| `[2, 7]` | 9 | `[1, 2]` | Minimum array length. |
| `[-1, 0]` | -1 | `[1, 2]` | Negative values and a negative target. |
| `[1, 2, 3, 4, 5]` | 6 | `[1, 5]` | A pair at opposite ends. |
| `[1, 2, 3, 4, 6]` | 10 | `[4, 5]` | Several pointer moves before the match. |
| `[1, 1, 3, 5]` | 2 | `[1, 2]` | Duplicate values at distinct positions. |

The array is non-decreasing, not strictly increasing. Equal values are allowed, and the same value may be used twice only when it occurs at two different indices. The `left < right` condition handles that distinction.

## Common mistakes

- **Returning zero-based indices.** The array offsets are zero-based, but the required answer is 1-based. Add one to both positions.
- **Moving the wrong pointer.** A sum below the target requires a larger candidate, so move `left`. A sum above the target requires a smaller candidate, so move `right`.
- **Moving both pointers.** Only one endpoint is proven impossible on each comparison. Moving both can skip the answer.
- **Using a hash map by habit.** It gives linear average time but violates the constant-extra-space requirement.
- **Stopping on `left <= right`.** The same element cannot be used twice, so the loop must require `left < right`.
- **Assuming strict sorting.** Non-decreasing order permits duplicates. The proof relies on monotonic order, not unique values.

## Interview follow-ups

**What if the input were not sorted?** The pointer decisions would no longer be valid. A hash map is a natural alternative when extra space is allowed. Sorting first changes the original positions and costs `O(n log n)` time; preserving original indices would require storing them.

**Could binary search solve it with constant extra space?** Yes. For each first index, binary-search the suffix for `target - numbers[i]`. That uses `O(n log n)` time and `O(1)` auxiliary space, but it repeats a logarithmic search where two pointers can make one linear pass.

**Why not use a sliding window?** A sliding window normally maintains a contiguous range. This problem asks for two positions that need not be adjacent. The two endpoints are independent candidates, so the two-pointer pattern is the right model.

**Does the method still work with negative numbers?** Yes. The proof uses sorted order and comparisons with the target, not non-negative values.

## Key takeaway

When an array is sorted, a comparison between its smallest and largest remaining values can eliminate one endpoint completely. The pointer movement is justified by the ordering, which is why the algorithm can discard candidates without backtracking.

For Two Sum II, that gives a single pass, constant auxiliary space and the required 1-based result.

## References

- [LeetCode 167: Two Sum II, Input Array Is Sorted](https://leetcode.com/problems/two-sum-ii-input-array-is-sorted/)
- [Kotlin solution in synchz/leetcode](https://github.com/synchz/leetcode/blob/main/kotlin/0167-two-sum-ii-input-array-is-sorted.kt)
- [Python solution in synchz/leetcode](https://github.com/synchz/leetcode/blob/main/python/0167-two-sum-ii-input-array-is-sorted.py)
