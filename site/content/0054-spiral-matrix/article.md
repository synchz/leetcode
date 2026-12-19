---
title: "LeetCode 54: Spiral Matrix"
cover: cover.png
source: article.md
---

**Medium · Top Interview 150 · Array · Matrix · Simulation**

Given an `m x n` matrix, return every element in clockwise spiral order. The traversal starts at the top-left corner, follows the outside edge, then continues through each inner layer.

The implementation uses four boundaries. Each boundary moves inward after its side has been read. The tricky part is deciding whether the bottom and left sides still exist after the top and right boundaries move.

![Spiral Matrix cover](assets/cover.png)

## Problem statement and constraints

The task is to return all matrix values in clockwise spiral order without changing the input matrix.

For example:

```text
Input:  [[1, 2, 3],
         [4, 5, 6],
         [7, 8, 9]]
Output: [1, 2, 3, 6, 9, 8, 7, 4, 5]
```

The official constraints are:

- `m == matrix.length`
- `n == matrix[i].length`
- `1 <= m, n <= 10`
- `-100 <= matrix[i][j] <= 100`

Both dimensions are at least one, so the supplied implementations can safely read `matrix[0]`. The matrix is rectangular, and every row has the same number of columns.

Official problem: [LeetCode 54, Spiral Matrix](https://leetcode.com/problems/spiral-matrix/).

## Why a direct traversal needs state

A normal row-by-row traversal has a fixed direction. Spiral order changes direction four times during each outer layer. One option is to keep a visited matrix, move one cell at a time, and turn whenever the next cell is outside the matrix or has already been visited.

That approach is easy to visualize, but the visited structure stores information that can be inferred from four moving edges. It needs `O(m * n)` additional space beyond the returned list.

The boundary approach avoids that extra structure. At any point, the unvisited region is a rectangle. Its first and last rows and columns are enough to describe exactly which cells remain.

## Track the four boundaries

The algorithm maintains four inclusive indexes:

| Variable | Meaning | Initial value |
| --- | --- | --- |
| `top` | First row not yet consumed | `0` |
| `bottom` | Last row not yet consumed | `m - 1` |
| `left` | First column not yet consumed | `0` |
| `right` | Last column not yet consumed | `n - 1` |

The active rectangle is `top..bottom` by `left..right`. While `top <= bottom` and `left <= right`, at least one row and one column remain.

Each iteration reads the sides in clockwise order:

1. Read the top row from `left` through `right`, then increment `top`.
2. Read the right column from the new `top` through `bottom`, then decrement `right`.
3. If a row remains, read the bottom row from `right` down to `left`, then decrement `bottom`.
4. If a column remains, read the left column from `bottom` down to `top`, then increment `left`.

The order of these updates matters. After the top row is consumed, the right-column traversal must start at the updated `top`; otherwise the top-right corner is added twice. After the right column is consumed, the bottom row must stop at the updated `right` so the bottom-right corner is not repeated.

The two conditional checks protect the cases where the remaining rectangle has collapsed to one row or one column.

## Walk through a 3 x 4 matrix

Use the second official example:

```text
1   2   3   4
5   6   7   8
9  10  11  12
```

Initial boundaries are `top = 0`, `bottom = 2`, `left = 0`, and `right = 3`.

**Top row:** append `1, 2, 3, 4`. Then set `top = 1`.

**Right column:** append `8, 12`, using rows `1..2` in column `3`. Then set `right = 2`.

**Bottom row:** `top <= bottom` is still true, so append `11, 10, 9` from column `2` down to column `0`. Then set `bottom = 1`.

**Left column:** `left <= right` is still true, so append `5` from row `1` in column `0`. Then set `left = 1`.

The remaining rectangle contains `6` and `7`. The next iteration reads its top row, `6, 7`, and moves `top` to `2`. The loop condition is now false because `top > bottom`.

The complete output is:

```text
[1, 2, 3, 4, 8, 12, 11, 10, 9, 5, 6, 7]
```

The animation below follows the same input and the same clockwise order. The static image provides the same traversal phases when GIF playback is unavailable.

![Animated spiral traversal of the 3 by 4 example](assets/spiral-traversal.gif)

![Static fallback for the spiral traversal](assets/spiral-traversal-fallback.png)

## Kotlin implementation

File: [`kotlin/0054-spiral-matrix.kt`](https://github.com/synchz/leetcode/blob/main/kotlin/0054-spiral-matrix.kt)

```kotlin
class Solution {
    fun spiralOrder(matrix: Array<IntArray>): List<Int> {
        val result = mutableListOf<Int>()
        var top = 0
        var bottom = matrix.size - 1
        var left = 0
        var right = matrix[0].size - 1
        while (top <= bottom && left <= right) {
            for (c in left..right) result.add(matrix[top][c])
            top++
            for (r in top..bottom) result.add(matrix[r][right])
            right--
            if (top <= bottom) {
                for (c in right downTo left) result.add(matrix[bottom][c])
                bottom--
            }
            if (left <= right) {
                for (r in bottom downTo top) result.add(matrix[r][left])
                left++
            }
        }
        return result
    }
}
```

`result` stores values in the order they are visited. The four indexes describe the current unvisited rectangle. Kotlin's `left..right` includes both endpoints, which is why the top-row loop visits the rightmost column too.

After the top row is read, `top++` removes it from the active region. The next loop begins at this new row. Similarly, `right--` removes the rightmost column before the bottom row is read in reverse.

The `if (top <= bottom)` guard is needed before reading the bottom row. The `if (left <= right)` guard is needed before reading the left column. Kotlin's `downTo` creates a descending inclusive range. If its start is below its end, it produces no elements, but the guards still express the geometry and avoid relying on empty-range behavior to explain correctness.

## Python implementation

File: [`python/0054-spiral-matrix.py`](https://github.com/synchz/leetcode/blob/main/python/0054-spiral-matrix.py)

```python
from typing import List

class Solution:
    def spiralOrder(self, matrix: List[List[int]]) -> List[int]:
        result = []
        top, bottom = 0, len(matrix) - 1
        left, right = 0, len(matrix[0]) - 1
        while top <= bottom and left <= right:
            for c in range(left, right + 1):
                result.append(matrix[top][c])
            top += 1
            for r in range(top, bottom + 1):
                result.append(matrix[r][right])
            right -= 1
            if top <= bottom:
                for c in range(right, left - 1, -1):
                    result.append(matrix[bottom][c])
                bottom -= 1
            if left <= right:
                for r in range(bottom, top - 1, -1):
                    result.append(matrix[r][left])
                left += 1
        return result
```

The logic is the same as the Kotlin version. The main language difference is that Python's `range` excludes its stop value. Therefore, the forward top-row loop stops at `right + 1`, while the reverse bottom-row loop uses `left - 1` as its stop.

The reverse left-column loop also uses `top - 1`. These stop values are easy to get wrong because the traversal itself uses inclusive boundaries, while Python's range uses an exclusive endpoint.

## Why the algorithm is correct

At the start of every iteration, the rectangle bounded by `top`, `bottom`, `left`, and `right` contains exactly the matrix cells that have not yet been appended to `result`.

Each side traversal visits one edge of that rectangle in the required clockwise direction. The boundary is then moved inward, so the cells on that edge are excluded from all later iterations. The right-column traversal starts below the already consumed top row, and the bottom-row traversal ends before the already consumed right column. The two guards ensure that the bottom and left edges are read only when they still belong to the remaining rectangle.

After all four sides are processed, the remaining unvisited cells form the smaller rectangle described by the updated boundaries. This preserves the invariant for the next iteration. The loop stops when either dimension becomes empty, meaning no unvisited cells remain. Since every appended value comes from the active rectangle and every consumed edge is removed, every matrix element is returned exactly once and in clockwise spiral order.

## Complexity analysis

Let `m` be the number of rows and `n` the number of columns.

**Time: `O(m * n)`.** Every matrix cell is appended exactly once. The four loops together do not revisit consumed cells, and boundary updates take constant time. The total number of append operations is exactly `m * n`.

**Auxiliary space: `O(1)`, excluding the returned list.** The algorithm stores four indexes and a fixed number of local variables. The result itself contains `m * n` values, so the output space is `O(m * n)`. This distinction matters when comparing the boundary approach with a visited-matrix simulation, which needs another `O(m * n)` structure.

## Edge cases worth checking

| Shape | Example | Expected output | What it checks |
| --- | --- | --- | --- |
| Single cell | `[[7]]` | `[7]` | The first top-row pass consumes the only cell. |
| Single row | `[[1, 2, 3, 4]]` | `[1, 2, 3, 4]` | The bottom-row guard prevents a reverse duplicate pass. |
| Single column | `[[1], [2], [3]]` | `[1, 2, 3]` | The left-column guard prevents a second visit. |
| Two by two | `[[1, 2], [3, 4]]` | `[1, 2, 4, 3]` | All four sides are visited once. |
| Odd square | `[[1,2,3],[4,5,6],[7,8,9]]` | `[1,2,3,6,9,8,7,4,5]` | The center cell is returned on the final layer. |
| Rectangular | `[[1,2,3,4],[5,6,7,8],[9,10,11,12]]` | `[1,2,3,4,8,12,11,10,9,5,6,7]` | The inner region can be a row rather than a square. |

## Common mistakes

- **Reading the top-right corner twice.** Increment `top` before starting the right-column traversal.
- **Reading the bottom-right corner twice.** Decrement `right` before traversing the bottom row.
- **Reading a collapsed bottom row.** Check `top <= bottom` after consuming the top row and right column.
- **Reading a collapsed left column.** Check `left <= right` after consuming the top row, right column and bottom row.
- **Using the wrong Python stop value.** `range` excludes its stop argument. Use `right + 1`, `left - 1`, and `top - 1` where the corresponding boundary is inclusive.
- **Assuming the matrix can be empty.** The official constraints guarantee at least one row and one column. If this method is reused outside LeetCode, add an empty-input guard before reading `matrix[0]`.

## Interview follow-up: can the result be streamed?

The traversal does not need to keep the entire output list if the caller can consume values incrementally. The same boundary state can drive a callback, iterator or sequence builder. That changes output storage ownership, but it does not change the traversal cost: all `m * n` cells still need to be visited.

For the LeetCode interface, the method must return a list, so storing the result is required. The useful optimization here is removing the separate visited matrix, not trying to avoid the output allocation.

## References

- [LeetCode 54, Spiral Matrix](https://leetcode.com/problems/spiral-matrix/)
- [Kotlin source](https://github.com/synchz/leetcode/blob/main/kotlin/0054-spiral-matrix.kt)
- [Python source](https://github.com/synchz/leetcode/blob/main/python/0054-spiral-matrix.py)
- [synchz/leetcode repository](https://github.com/synchz/leetcode)

The Kotlin and Python source filenames above identify the intended repository locations. The supplied implementations are reproduced verbatim in this article.
