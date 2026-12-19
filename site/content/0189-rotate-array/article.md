---
title: Rotate Array with three reversals | LeetCode 189
source: PAGES-LC-0189-article.md
---

How do you move every element of an array three positions to the right without allocating another array? Repeated shifts solve the problem, but the work becomes expensive as the rotation count grows.

The useful observation in Rotate Array, a Medium problem, is that the rotation only needs to exchange the positions of two contiguous groups while preserving the order inside each group. Three reversals accomplish exactly that.

## What the problem asks

Modify the supplied array `nums` in place so that every element moves `k` positions to the right. Elements that pass the last index wrap around to the start.

```text
nums = [1, 2, 3, 4, 5, 6, 7]
k = 3

Expected: [5, 6, 7, 1, 2, 3, 4]
```

The [official problem](https://leetcode.com/problems/rotate-array/) allows arrays of 1 to 100,000 elements, a rotation count from 0 to 100,000, and signed 32-bit integer values. The follow-up asks whether the rotation can use constant extra space.

Let `n = nums.length` (or `len(nums)` in Python) and `shift = k % n`. A rotation by `n` returns every element to its original index, so only the remainder matters. For example, rotating seven elements by ten positions has the same effect as rotating them by three.

## From shifting to exchanging blocks

One approach is to save the last element, move the other `n - 1` elements right by one index, and put the saved element at index 0. Repeating that operation `shift` times requires O(n × shift) time and O(1) auxiliary space. Every rotation moves elements that were already moved during the previous rotation.

A faster approach allocates a second array of size `n`. For each original index `i`, place its element at `(i + shift) % n`, then copy the resulting array back into `nums`. This takes O(n) time and O(n) auxiliary space. It avoids repeated shifts, but does not satisfy the constant space follow-up.

To remove the second array, look at the original array as two blocks:

```text
A = [1, 2, 3, 4]
B = [5, 6, 7]

Original order: A B
Required order: B A
```

Block B contains the last `shift` elements. The problem is to bring B before A without reversing the internal order of either block.

Reverse the entire array first. This moves B to the front and A to the back, but reverses the elements inside both groups. Now reverse each group separately to restore its internal order. All of this can be done with two pointers and one temporary value.

## Walk through the three reversals

For the example, `n = 7` and `shift = 3`. Both ends of each range are inclusive.

| Operation | Array after operation |
| --- | --- |
| Initial array | `[1, 2, 3, 4, 5, 6, 7]` |
| Reverse indices 0 through 6 | `[7, 6, 5, 4, 3, 2, 1]` |
| Reverse indices 0 through 2 | `[5, 6, 7, 4, 3, 2, 1]` |
| Reverse indices 3 through 6 | `[5, 6, 7, 1, 2, 3, 4]` |

![Animated flowchart of three reversals, with the array values, inclusive ranges, pointer checks and swaps changing at every step.](assets/lc189-operation-flow.gif)

*The highlighted range indicates which reversal is running. Each pair of pointer positions is checked before a swap.*

During the first reversal, `i = 0` and `j = 6`. Swap 1 and 7, then advance both pointers inward. The next swap exchanges 2 and 6; the third exchanges 3 and 5. When both pointers reach index 3, `i < j` is false, so the value 4 stays where it is.

After the whole array is reversed, the first three values are `[7, 6, 5]`. Which range must be reversed next to put 5 at the first index without disturbing the remaining four values? Reverse indices 0 through `shift - 1`, which is 2. The last reversal starts at index 3 and restores the order of A.

## Kotlin implementation

This is the two-pointer implementation from the [Kotlin solution](https://github.com/synchz/leetcode/blob/main/kotlin/0189-rotate-array.kt). It modifies the original `IntArray` and returns `Unit`.

```kotlin
class Solution {
    fun rotate(nums: IntArray, k: Int): Unit {
        val n = nums.size
        val shift = k % n
        reverse(nums, 0, n - 1)
        reverse(nums, 0, shift - 1)
        reverse(nums, shift, n - 1)
    }

    private fun reverse(nums: IntArray, from: Int, to: Int) {
        var i = from
        var j = to
        while (i < j) {
            val temp = nums[i]
            nums[i] = nums[j]
            nums[j] = temp
            i++
            j--
        }
    }
}
```

The helper uses inclusive bounds. When `shift = 0`, the second call receives `from = 0` and `to = -1`. Since `i < j` is false, it never reads an invalid index. The first and third reversals cancel each other. An early return would save this unnecessary work, but is not needed for correctness.

The temporary value is important. Assigning `nums[i] = nums[j]` without preserving the old value of `nums[i]` would overwrite an element that still needs to move to index `j`.

## Python implementation

The [Python solution](https://github.com/synchz/leetcode/blob/main/python/0189-rotate-array.py) follows the same reversal order using Python's list operations. The import makes its type annotation usable outside LeetCode.

```python
from typing import List

class Solution:
    def rotate(self, nums: List[int], k: int) -> None:
        n = len(nums)
        k %= n
        # reverse all, then each part
        nums.reverse()
        nums[:k] = nums[:k][::-1]
        nums[k:] = nums[k:][::-1]
```

`nums.reverse()` reverses the original list without making a new list. In contrast, `nums[:k][::-1]` creates temporary slices, and slice assignment copies their elements into the original list. The suffix behaves similarly. This still modifies the caller's list, but requires O(n) auxiliary space.

If the constant space follow-up applies to Python as well, use explicit pointer swaps instead. Here is an alternative implementation, separate from the repository version:

```python
from typing import List

class Solution:
    def rotate(self, nums: List[int], k: int) -> None:
        n = len(nums)
        shift = k % n

        def reverse(i: int, j: int) -> None:
            while i < j:
                nums[i], nums[j] = nums[j], nums[i]
                i += 1
                j -= 1

        reverse(0, n - 1)
        reverse(0, shift - 1)
        reverse(shift, n - 1)
```

This version follows the same pointer movement shown in the animation. For the constant space requirement, I prefer the explicit helper: its allocations and index boundaries are easy to reason about in either language.

## Why it works

Write the original array as AB, where A contains the first `n - shift` elements and B contains the last `shift` elements. Denote the reversal of a block X by `rev(X)`.

The three operations produce these states:

```text
AB
rev(B) rev(A)
B rev(A)
BA
```

Reversing a sequence twice restores its original order. After the first reversal, the first `shift` positions contain `rev(B)`; the rest contain `rev(A)`. Reversing those exact ranges produces B and A in their original internal order, so BA is precisely the right rotation.

Inside each two-pointer reversal, the invariant is that all positions outside the current pointer interval, within the selected range, already hold their final reversed values. A swap puts both endpoints in their final positions. Advancing `i` and decrementing `j` preserves the invariant and decreases the remaining interval until the pointers meet or cross. At that point every position in the range is correct, including any middle element, so the helper terminates.

This proof does not depend on elements being distinct or positive.

## Time and space complexity

The number of swaps in the Kotlin helper for a range of length `m` is `floor(m / 2)`. Across the three reversals, the total is:

```text
floor(n / 2) + floor(shift / 2) + floor((n - shift) / 2)
```

Each swap costs constant time, and the total is bounded by `n`. Even when `shift = 0`, the repository implementations still reverse the full array twice. The reversal method therefore takes O(n) time in the worst case; it is linear for the supplied implementations, independent of the original size of `k`.

| Approach | Time | Auxiliary space |
| --- | --- | --- |
| Repeated single shifts (after modulo) | O(1 + n × shift) | O(1) |
| Temporary array and copy back | O(n) | O(n) |
| Kotlin three reversals | O(n) | O(1) |
| Python slice based three reversals | O(n) | O(n) |
| Python pointer based alternative | O(n) | O(1) |

The Python slice based version processes a prefix of length `shift` and a suffix of length `n - shift`. Their lengths sum to `n`. Creating the slices, reversing them and copying them back all contribute linear time; the temporary lists can have length proportional to `n`. The pointer based implementations store only a fixed number of indices and values, and use no recursion. None of these approaches needs a separate returned result array.

## Boundary cases worth checking

| Input | k | Expected mutated array |
| --- | ---: | --- |
| `[-1, -100, 3, 99]` | 2 | `[3, 99, -1, -100]` |
| `[1, 2, 3, 4]` | 0 | `[1, 2, 3, 4]` |
| `[1, 2, 3, 4]` | 4 | `[1, 2, 3, 4]` |
| `[1, 2, 3, 4]` | 6 | `[3, 4, 1, 2]` |
| `[42]` | 100000 | `[42]` |
| `[2, -1, 2, -1]` | 1 | `[-1, 2, -1, 2]` |

One common mistake is reversing the prefix through index `shift` instead of `shift - 1`. The range then contains one element too many. Another is treating `k` as the prefix length before reducing it modulo `n`.

The official input guarantees a nonempty array. For a reusable rotation utility that accepts empty arrays, return before computing `k % n`; the problem's implementation does not need that guard.

## An interview follow-up

A different constant space method follows the index permutation `(i + shift) % n`, carrying one displaced value at a time around each cycle. If `n` and `shift` have a common divisor, that permutation contains multiple disjoint cycles, so traversing only one leaves some indices unchanged. It can also achieve O(n) time and O(1) auxiliary space when implemented with a moved-element count.

Three reversals are often easier to explain and review because each operation has an explicit range. Cycle replacement is worth considering if the number of writes matters: it can move each element to its destination once, while reversals may move the same element twice.

## References

- [LeetCode 189. Rotate Array](https://leetcode.com/problems/rotate-array/)
- [Kotlin repository solution](https://github.com/synchz/leetcode/blob/main/kotlin/0189-rotate-array.kt)
- [Python repository solution](https://github.com/synchz/leetcode/blob/main/python/0189-rotate-array.py)
