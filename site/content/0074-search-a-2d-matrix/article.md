---
title: "LeetCode 74: Search a 2D Matrix Without Flattening It"
cover: lc74-cover.png
source: article.md
---

A matrix with sorted rows does not always support binary search across all of its elements. LeetCode 74 gives us one additional guarantee: every row starts with a value greater than the previous row's final value.

That changes the search from a two-dimensional problem into an ordinary binary search. We can use the matrix as a sorted array without allocating an array or moving a single element.

## What are we searching?

Given a rectangular integer matrix and a target, return a Boolean indicating whether the target occurs anywhere in the matrix.

For example:

```text
matrix = [
  [ 1,  3,  5,  7],
  [10, 11, 16, 20],
  [23, 30, 34, 60]
]
target = 3
result = true
```

Searching for 13 in the same matrix returns `false`.

The important ordering guarantee has two parts. Values within each row never decrease, and the first value in each subsequent row exceeds the final value of the preceding row. The dimensions `m` and `n` each range from 1 to 100, and values (including the target) lie between -10,000 and 10,000.

The required running time is O(log(m * n)).

**Difficulty:** Medium | **Pattern:** Binary search | **List:** Top Interview 150

## Start with the straightforward options

A nested loop can compare each element with the target and stop at the first match. It is easy to implement but may examine all `m * n` elements when the target is absent.

A slightly better idea is to binary search each row. This takes O(m log(n + 1)) time in the worst case because it may need to search every row. It still does not use the global ordering guarantee.

We could also concatenate the rows and apply binary search to the new array. The resulting array is sorted:

```text
[1, 3, 5, 7, 10, 11, 16, 20, 23, 30, 34, 60]
```

The binary search itself would be logarithmic, but constructing that array takes O(m * n) time and additional space. The problem asks for logarithmic time for the entire operation, so copying the values defeats the improvement.

The useful observation is that binary search only needs to access the value at a given position. It does not require that every element be stored in a separate flat array.

## Treat the matrix as a virtual sorted array

Let `m` be the number of rows, `n` the number of columns, and `N = m * n` the total number of elements.

Imagine using indices from 0 to N - 1, ordered row by row. Each complete row occupies exactly `n` consecutive virtual positions. Dividing an index by `n` gives the number of complete rows before that position; the remainder gives the offset within its row.

```text
row = index / n       (integer division)
col = index % n
index = row * n + col
```

For a matrix with four columns, virtual index 5 maps to row 1, column 1. Its actual value is `matrix[1][1] = 11`.

The virtual indices map as follows:

| Matrix row | Values | Virtual indices |
|---|---|---|
| 0 | 1, 3, 5, 7 | 0, 1, 2, 3 |
| 1 | 10, 11, 16, 20 | 4, 5, 6, 7 |
| 2 | 23, 30, 34, 60 | 8, 9, 10, 11 |

The sequence is globally sorted. The row boundary between 7 and 10 is just as valid for binary search as the boundary between 5 and 7.

## Maintain an inclusive search range

The algorithm needs only three index variables and the value read from the matrix.

- `lo` starts at 0 and marks the first remaining virtual index.
- `hi` starts at N - 1 and marks the last remaining virtual index.
- `mid` is the integer midpoint of that inclusive range.

While `lo <= hi`, calculate `mid`, map it to the corresponding row and column, and compare the matrix value with the target.

If the value equals the target, return `true`. If it is smaller, the target cannot be at `mid` or any earlier position, so assign `lo = mid + 1`. Otherwise, assign `hi = mid - 1`.

Once `lo > hi`, no candidate indices remain. Return `false`.

## Walk through the search

Use the same matrix and target 3 from the example. The search begins with `lo = 0` and `hi = 11`.

![Animated flowchart of binary search for target 3, with the current bounds, mapped matrix cell and comparison highlighted.](assets/lc74-binary-search-flow.gif)

*The search visits virtual indices 5, 2, 0 and 1. Only the active interval changes; the matrix stays in place.*

| Iteration | lo | hi | mid | (row, col) | value | Decision |
|---|---:|---:|---:|---|---:|---|
| 1 | 0 | 11 | 5 | (1, 1) | 11 | hi = 4 |
| 2 | 0 | 4 | 2 | (0, 2) | 5 | hi = 1 |
| 3 | 0 | 1 | 0 | (0, 0) | 1 | lo = 1 |
| 4 | 1 | 1 | 1 | (0, 1) | 3 | Return true |

After iteration 2, only virtual indices 0 and 1 remain. Which cell will the next midpoint select? Integer division rounds the midpoint down to 0. Its value is 1, so we discard that index and move `lo` to 1. The next comparison finds the target.

For the absent target 13, follow the same bounds. After 11, the range is [6, 11], whose midpoint is 8 (23). The range becomes [6, 7], midpoint 6 (16), and then [6, 5]. The algorithm returns `false` without visiting index 7.

## Kotlin implementation

```kotlin
class Solution {
    fun searchMatrix(matrix: Array<IntArray>, target: Int): Boolean {
        val n = matrix[0].size
        var lo = 0
        var hi = matrix.size * n - 1
        while (lo <= hi) {
            val mid = (lo + hi) / 2
            val value = matrix[mid / n][mid % n]
            when {
                value == target -> return true
                value < target -> lo = mid + 1
                else -> hi = mid - 1
            }
        }
        return false
    }
}
```

Kotlin performs integer division for two `Int` operands. With nonnegative virtual indices, `mid / n` selects the row and `mid % n` selects the column.

The repository implementation calculates `mid` as `(lo + hi) / 2`. Here, the maximum matrix size is 10,000 elements, so the sum of two valid bounds is at most 19,998. For a larger generic implementation, prefer `lo + (hi - lo) / 2` and ensure that the element count fits the index type.

## Python implementation

```python
class Solution:
    def searchMatrix(self, matrix: list[list[int]], target: int) -> bool:
        n = len(matrix[0])
        lo, hi = 0, len(matrix) * n - 1
        while lo <= hi:
            mid = (lo + hi) // 2
            value = matrix[mid // n][mid % n]
            if value == target:
                return True
            if value < target:
                lo = mid + 1
            else:
                hi = mid - 1
        return False
```

Python uses `//` for integer floor division. Ordinary division with `/` returns a floating point value, which cannot be used directly as a list index. The modulo expression is the same as in Kotlin.

Neither implementation allocates a flattened list. Each iteration reads one matrix element and updates at most one bound. Both implementations rely on the official guarantee that the matrix has at least one row and one column.

## Why does it work?

Define a conceptual sequence `A[k] = matrix[k / n][k % n]` for all virtual indices from 0 to N - 1, using integer division. Every consecutive pair in this sequence is sorted either within a row or across a row boundary. Consequently, the entire sequence is nondecreasing.

The invariant is: if the target exists and has not already been found, at least one occurrence lies in the inclusive interval [lo, hi].

Initially, the interval spans every virtual index, so the invariant holds.

Suppose `A[mid] < target`. Because the sequence is sorted, every index at or before `mid` has a value no greater than `A[mid]`. None can equal the target. Setting `lo = mid + 1` preserves the invariant.

If `A[mid] > target`, the same reasoning excludes `mid` and every later index. Setting `hi = mid - 1` therefore preserves the invariant. When the values match, the algorithm has found a genuine occurrence and returns `true`.

Each unsuccessful comparison removes the midpoint and at least one half of the remaining interval (rounding down where necessary). The interval strictly shrinks, so the loop terminates. If it terminates with `lo > hi`, the interval is empty, and the invariant implies the target does not occur.

## Time and space complexity

With `m` rows, `n` columns and `N = m * n`:

| Approach | Worst-case time | Auxiliary space |
|---|---|---|
| Scan every element | O(m * n) | O(1) |
| Binary search each row | O(m log(n + 1)) | O(1) |
| Copy and binary search | O(m * n) | O(m * n) |
| Virtual binary search | O(log(N + 1)) | O(1) |

The virtual search halves its remaining interval at each unsuccessful iteration. At most floor(log2(N)) + 1 midpoint comparisons are needed for N >= 1. This is O(log(m * n)) in the conventional problem notation (with one comparison possible for N = 1).

Division, remainder, matrix indexing and comparisons take constant time under the problem's bounded integer model. The best case is one comparison, O(1). The iterative implementation keeps only a fixed number of scalars, so auxiliary space is O(1); the Boolean output also occupies constant space. There is no recursion or hidden array copy.

## Edge cases and a common mistake

| Matrix | Target | Expected |
|---|---:|---|
| [[5]] | 5 | true |
| [[5]] | 4 | false |
| [[1, 2, 4, 8]] | 8 | true |
| [[-3], [0], [7]] | 0 | true |
| [[1, 1, 2], [4, 4, 9]] | 4 | true |
| [[-10000, 10000]] | 0 | false |

A common mistake is dividing the midpoint by the number of rows rather than columns. With three rows and four columns, index 5 would map to row 1, column 2 if you incorrectly used 3 as the divisor and modulus. That would read 16 instead of 11 and break the sorted index mapping.

Another mistake is changing the inclusive bounds to `lo = mid` or `hi = mid` without redesigning the loop. A singleton interval could then repeat forever.

## When would I use a different approach?

Two binary searches are also valid: locate the candidate row using its boundaries and then search within that row. The worst-case bound is O(log(m + 1) + log(n + 1)) with O(1) auxiliary space. It has the same asymptotic time requirement, but there are two search phases to implement.

Be careful when the rows and columns are individually sorted but the last value of a row can be greater than the first value of the next row. For example, [[1, 4], [2, 5]] satisfies row and column ordering but its flattened sequence is [1, 4, 2, 5]. The virtual binary search is not valid in that case. A top-right staircase search can handle that different ordering guarantee in O(m + n) time.

The interview takeaway is to identify what the ordering guarantee lets you discard. Here, it establishes a sorted sequence and a constant-time mapping from a virtual position to a physical cell.

## References

- [LeetCode 74: Search a 2D Matrix](https://leetcode.com/problems/search-a-2d-matrix/) (problem and sample inputs)
- [Kotlin solution](https://github.com/synchz/leetcode/blob/main/kotlin/0074-search-a-2d-matrix.kt)
- [Python solution](https://github.com/synchz/leetcode/blob/main/python/0074-search-a-2d-matrix.py)
