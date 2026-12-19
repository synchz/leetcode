---
title: "LeetCode 80: Remove Duplicates from Sorted Array II"
cover: lc80-cover.png
source: PAGES-LC-0080-article.md
---

For `[1, 1, 1, 2, 2, 3]`, we need to skip the third 1 without shifting the rest of the array. LeetCode 80 gives us sorted input, so we can decide whether to retain a value by looking at just one element in the part of the array we have already compacted.

## What the problem requires

[Remove Duplicates from Sorted Array II](https://leetcode.com/problems/remove-duplicates-from-sorted-array-ii/) is a Medium problem. Given a sorted integer array, retain at most two copies of each distinct value while preserving their order. Modify the original array and return the number of retained elements, `k`.

The judge reads only the first `k` positions. The physical array length stays the same, and the remaining positions can contain anything.

Take the first example from the problem:

```text
Input:    [1, 1, 1, 2, 2, 3]
Return:   5
Prefix:   [1, 1, 2, 2, 3]
```

The input has between 1 and 30,000 elements, each between -10,000 and 10,000, inclusive. The important requirements are sorted input and constant extra memory.

## Start with a separate result array

A straightforward approach scans the input and appends each value to a new list unless that list already ends with two copies of the value.

```python
kept = []
for n in nums:
    if len(kept) < 2 or n != kept[-2]:
        kept.append(n)
```

This produces the correct sequence. However, if every value is distinct, the new list contains as many elements as the input. Even if we copy it back into `nums` afterward, we still need linear extra storage.

Repeatedly deleting the third occurrence directly from an array-backed list also has a cost. Every deletion can shift the remaining elements. For an input with many duplicates, repeatedly shifting the suffix can make the total work quadratic.

There is already enough room in `nums` to hold the result. We can use its front portion as the output list.

## Use the written prefix to make the decision

We scan each value `n` from left to right. A write index `k` is also the number of elements retained so far. Positions before `k` form the valid output prefix; position `k` is where the next retained value goes.

When fewer than two elements have been retained, we can always keep the next value. Otherwise, compare the current value with `nums[k - 2]`, the second-to-last retained element.

Why does this work? The prefix is sorted, so if the current value equals its second-to-last element, the last element must have the same value too. Keeping the current value would introduce a third copy.

If the values differ, at most one copy of the current value can be at the end of the prefix, so there is room for another.

The condition is:

```text
k < 2 or n != nums[k - 2]
```

When it is true, write `n` to `nums[k]` and increment `k`. Otherwise, leave the prefix unchanged and continue reading.

This is a two-pointer pattern even though the read index is implicit in the loop. I prefer it to tracking a separate run length for this problem because the output prefix already contains the evidence needed for the decision.

![Flowchart of the in-place duplicate filter, with a trace of all six input values and the final retained prefix.](assets/lc80-flow-trace.png)

*The read position moves every iteration. The write position advances only when the current value is retained.*

## Walk through the first example

Start with `nums = [1, 1, 1, 2, 2, 3]` and `k = 0`. The read index below identifies the current loop value, while `k` is the write index before the decision.

```text
Read  n  k before  Action   k after  Valid prefix
  0   1     0       Keep       1     [1]
  1   1     1       Keep       2     [1, 1]
  2   1     2       Skip       2     [1, 1]
  3   2     2       Keep       3     [1, 1, 2]
  4   2     3       Keep       4     [1, 1, 2, 2]
  5   3     4       Keep       5     [1, 1, 2, 2, 3]
```

At read index 2, the current value is 1. Because `k = 2`, we compare it with `nums[0]`, which is also 1. Skip this value; the first two copies are already in the valid prefix.

At read index 3, we encounter 2. It differs from `nums[0]`, so we overwrite position 2 with 2. Now `k = 3`.

Pause before the next iteration. The next value is also 2. Which element should we compare against to decide whether to keep it?

We compare with `nums[1]`, which is 1. The values differ, so we retain the second 2. Comparing with the previous retained element instead would reject this valid duplicate.

At the end, the physical array is `[1, 1, 2, 2, 3, 3]`. Return 5. The final 3 lies outside the valid prefix and is irrelevant to the judge.

## Kotlin implementation

```kotlin
class Solution {
    fun removeDuplicates(nums: IntArray): Int {
        var k = 0
        for (n in nums) {
            // keep a number if fewer than two copies are already kept
            if (k < 2 || n != nums[k - 2]) {
                nums[k] = n
                k++
            }
        }
        return k
    }
}
```

The `||` operator short-circuits. If `k < 2`, Kotlin never evaluates the second operand, avoiding an invalid negative index.

The write occurs before incrementing `k` because `k` points to the first available output position. With `IntArray`, assigning to an existing index changes the underlying array without allocating a replacement array.

## Python implementation

```python
from typing import List

class Solution:
    def removeDuplicates(self, nums: List[int]) -> int:
        k = 0
        for n in nums:
            if k < 2 or n != nums[k - 2]:
                nums[k] = n
                k += 1
        return k
```

Python's `or` short-circuits as well. Unlike Kotlin, a negative list index can refer to an element near the end of the list, which is another reason to keep the guard first.

The loop safely modifies list elements by index because it does not change the list length and never writes into a future unread position. Avoid using `nums[:k]` as the return value. That creates a new list and returns the wrong type for the judge.

Both implementations are available in the [Kotlin solution](https://github.com/synchz/leetcode/blob/main/kotlin/0080-remove-duplicates-from-sorted-array-ii.kt) and [Python solution](https://github.com/synchz/leetcode/blob/main/python/0080-remove-duplicates-from-sorted-array-ii.py) in my public practice repository. The Python version above includes an explicit standard-library type import for use outside LeetCode.

## Why the algorithm is correct

Let `r` be the number of input elements already processed. Before every iteration, maintain this invariant:

- The first `k` positions contain exactly the valid, ordered result for the first `r` original input elements, with every value retained at most twice.
- `0 <= k <= r`. Therefore, all positions from `r` onward still contain the original unread values.

Initially both counts are zero, so the invariant holds.

Assume it holds before reading the next value `n`. If `k < 2`, there cannot already be two copies. If `k >= 2`, sorted order ensures that every retained copy of `n` is at the end of the prefix. Equality with `nums[k - 2]` means there are already two copies; skipping is required. Inequality means there are fewer than two, so appending is correct.

On a keep, writing to `nums[k]` cannot destroy a future unread value because `k <= r` and the current value has already been read. Incrementing `k` extends the valid prefix by exactly one element. On a skip, the prefix is unchanged. In either case, advancing the read position preserves the invariant.

The loop processes one input element per iteration, so it terminates after reading the entire array. The invariant then gives the required prefix, and `k` gives its length.

## Time and space complexity

Let `N` be the initial length of `nums`, and let `k` be the final number retained.

- Separate output list: O(N) time for one scan with amortized O(1) append, plus O(k) if the result is copied back. Extra storage is O(k), or O(N) in the worst case.
- Repeated individual deletion from an array-backed list: O(N²) worst-case time due to suffix shifts, and O(1) auxiliary space when the existing list is mutated directly.
- In-place compaction: O(N) time in the worst case and O(1) auxiliary space. Each element is read once, each iteration performs a constant number of index operations, and there are exactly k writes (including possible self-assignments).

The retained prefix occupies O(k) positions within the original array. It is not newly allocated output storage. No hashing, sorting, recursion, or copying is required.

## Edge cases worth checking

- `[7]` returns 1, with prefix `[7]`. The short-circuit guard prevents an invalid lookup.
- `[4, 4]` returns 2, with prefix `[4, 4]`. Two copies are allowed.
- `[5, 5, 5, 5]` returns 2, with prefix `[5, 5]`. Additional copies do not advance the write index.
- `[-3, -1, 0, 2]` returns 4, with all values retained.
- The second official example, `[0, 0, 1, 1, 1, 1, 2, 3, 3]`, returns 7 with prefix `[0, 0, 1, 1, 2, 3, 3]`.

A common implementation mistake is comparing against `nums[readIndex - 2]`. After a skip, the read and write positions diverge, and only the retained prefix reliably describes what has been accepted. For example, on `[0, 0, 0, 1, 1]`, skipping the third 0 and writing the first 1 changes position 2 to 1. At read index 4, comparing with position 2 incorrectly rejects the second 1. Comparing with `k - 2 = 1` instead reads 0 and correctly keeps it. The invariant is simpler and stronger when the comparison depends on `k`.

## An interview follow-up

Suppose the requirement changes from two copies to a positive limit `m`. Replace 2 in the condition with `m`:

```text
k < m or n != nums[k - m]
```

The same proof applies because a sorted prefix ending in at least `m` copies must have the current value at position `k - m`. A zero limit needs a separate return of 0. The scan still takes O(N) time and O(1) auxiliary space.

Without sorted input, the same look-back rule is insufficient because repeated values may be separated by other values. An explicit count structure would be one alternative, with additional storage proportional to the number of distinct values.

For sorted input, using the compacted prefix as state avoids an extra data structure and preserves the order of every retained element.

## References

- [LeetCode 80: Remove Duplicates from Sorted Array II](https://leetcode.com/problems/remove-duplicates-from-sorted-array-ii/)
- [Kotlin source](https://github.com/synchz/leetcode/blob/main/kotlin/0080-remove-duplicates-from-sorted-array-ii.kt) and [Python source](https://github.com/synchz/leetcode/blob/main/python/0080-remove-duplicates-from-sorted-array-ii.py), copyright 2026 synchz, [MIT License](https://github.com/synchz/leetcode/blob/main/LICENSE).
