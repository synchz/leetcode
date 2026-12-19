---
title: "LeetCode 48: Rotate Image"
cover: lc48-cover.png
source: article.md
---

**Medium · Top Interview 150 · Matrix · In-place transformation**

Rotate an (n `\times `{=tex}n) matrix 90 degrees clockwise. The input
must be modified directly, so the solution cannot build a second (n
`\times `{=tex}n) matrix and copy the rotated values into it.

The implementation uses two passes over the matrix. First, it transposes
the matrix across its main diagonal. Then it reverses each row. Both
operations are in-place, and together they produce the required
clockwise rotation.

![LeetCode 48 Rotate Image cover. A 3 by 3 matrix changes from 1 2 3, 4
5 6, 7 8 9 to 7 4 1, 8 5 2, 9 6 3.](assets/lc48-cover.png)

## Problem statement

Given an (n `\times `{=tex}n) integer matrix, rotate it 90 degrees
clockwise. Modify the input matrix directly.

For the input:

``` text
[
  [1, 2, 3],
  [4, 5, 6],
  [7, 8, 9]
]
```

the expected matrix is:

``` text
[
  [7, 4, 1],
  [8, 5, 2],
  [9, 6, 3]
]
```

The important constraint is the in-place requirement. The matrix is
square, and the rotation must happen in the same matrix object. The
method returns no new matrix.

Official problem: [LeetCode 48. Rotate
Image](https://leetcode.com/problems/rotate-image/).

## Start with where each cell moves

A clockwise rotation changes the position of every cell. A value that
starts at row (r) and column (c) moves to row (c) and column (n - 1 -
r).

In index notation:

\[ (r,c) `\rightarrow `{=tex}(c,n-1-r) \]

For a 3 by 3 matrix, the value at the top-left corner moves to the
top-right corner. The value at the bottom-left corner moves to the
top-left corner. Every row becomes a column, and the order within that
column is reversed.

A direct implementation could allocate another matrix and write each
value to its destination. That is easy to reason about, but it uses
(O(n\^2)) additional space. The problem asks us to avoid that
allocation.

The useful observation is that the required transformation can be split
into two operations that are both safe to perform in place.

## Derive the two-pass transformation

### 1. Transpose across the main diagonal

Transposition swaps the element at ((i,j)) with the element at ((j,i)).

``` text
Before:                 After transpose:

1  2  3                 1  4  7
4  5  6       ->        2  5  8
7  8  9                 3  6  9
```

The main diagonal remains unchanged because each diagonal element has
the same row and column index. Only cells above and below that diagonal
need to exchange values.

The loop therefore starts the inner index at `i + 1`:

``` kotlin
for (i in 0 until n) {
    for (j in i + 1 until n) {
        val temp = matrix[i][j]
        matrix[i][j] = matrix[j][i]
        matrix[j][i] = temp
    }
}
```

Starting at `i + 1` matters. If the inner loop started at zero, the
algorithm would swap a pair once and then swap it back when it reached
the mirrored position. It would also perform unnecessary diagonal
self-swaps.

For an (n `\times `{=tex}n) matrix, the transpose visits exactly:

\[ `\frac{n(n-1)}{2}`{=tex} \]

off-diagonal pairs. Every pair is processed once.

### 2. Reverse every row

After transposition, each original column has become a row, but its
values are in top-to-bottom order. A clockwise rotation needs those
values in the opposite order.

Reverse every row:

``` text
After transpose:        After row reversal:

1  4  7                 7  4  1
2  5  8       ->        8  5  2
3  6  9                 9  6  3
```

The combination gives the required mapping:

1.  Transposition moves the original cell ((r,c)) to ((c,r)).
2.  Reversing row (c) moves that value from column (r) to column
    (n-1-r).

The final position is therefore ((c,n-1-r)), which is exactly a
90-degree clockwise rotation.

## Walk through the example

Use the input matrix:

``` text
1  2  3
4  5  6
7  8  9
```

The transpose loop visits only positions above the diagonal.

  Swap                     Values exchanged   Matrix after the swap
  ------------------------ ------------------ -------------------------
  `(0, 1)` with `(1, 0)`   `2` and `4`        `1 4 3 / 2 5 6 / 7 8 9`
  `(0, 2)` with `(2, 0)`   `3` and `7`        `1 4 7 / 2 5 6 / 3 8 9`
  `(1, 2)` with `(2, 1)`   `6` and `8`        `1 4 7 / 2 5 8 / 3 6 9`

At this point, the matrix is transposed. The diagonal values `1`, `5`
and `9` have not moved.

The second pass reverses the rows independently:

  Row   Before        After
  ----- ------------- -------------
  `0`   `[1, 4, 7]`   `[7, 4, 1]`
  `1`   `[2, 5, 8]`   `[8, 5, 2]`
  `2`   `[3, 6, 9]`   `[9, 6, 3]`

The final matrix is:

``` text
7  4  1
8  5  2
9  6  3
```

The animated walkthrough below follows the same three transpose swaps
and three row reversals. The matrix shown beside the active operation is
updated after each step.

![Animated flowchart of LeetCode 48. The matrix is transposed through
swaps above the main diagonal, then each row is reversed to produce a 90
degree clockwise rotation.](assets/lc48-operation-flow.gif)

*The transpose pass exchanges each off-diagonal pair once. The
row-reversal pass then changes the order within each resulting row.*

If the destination cannot play the animation, use the static fallback
instead. It contains the same intermediate matrix states.

## Kotlin solution

File: `kotlin/0048-rotate-image.kt`

``` kotlin
class Solution {
    fun rotate(matrix: Array<IntArray>) {
        val n = matrix.size
        for (i in 0 until n) {
            for (j in i + 1 until n) {
                val temp = matrix[i][j]
                matrix[i][j] = matrix[j][i]
                matrix[j][i] = temp
            }
        }
        for (row in matrix) {
            row.reverse()
        }
    }
}
```

`n` is the matrix dimension. The nested loops transpose only the upper
triangle, excluding the diagonal. The temporary variable preserves one
value while its mirrored position is overwritten.

After the transpose, `row.reverse()` reverses each `IntArray` in place.
It does not create a replacement row. The function returns `Unit`,
matching the problem's requirement to mutate the input rather than
return a new matrix.

## Python solution

File: `python/0048-rotate-image.py`

``` python
from typing import List

class Solution:
    def rotate(self, matrix: List[List[int]]) -> None:
        n = len(matrix)
        for i in range(n):
            for j in range(i + 1, n):
                matrix[i][j], matrix[j][i] = matrix[j][i], matrix[i][j]
        for row in matrix:
            row.reverse()
```

Python's tuple assignment swaps the two mirrored cells without an
explicit temporary variable. The nested loop has the same bounds as the
Kotlin implementation, so each off-diagonal pair is exchanged exactly
once.

`row.reverse()` mutates the existing list. It is different from
`row[::-1]`, which creates a new list. The supplied implementation uses
the in-place operation and keeps the auxiliary space constant.

Both implementations are the exact solutions supplied for this article.
The algorithm and code are intentionally kept aligned.

## Why the algorithm is correct

Consider an arbitrary element (A\[r\]\[c\]) in the original matrix.

After transposition, the element is at:

\[ A\[c\]\[r\] \]

The algorithm then reverses row (c). Reversing a row of length (n) maps
column (r) to column (n-1-r). The element therefore ends at:

\[ A\[c\]\[n-1-r\] \]

That is the destination of a 90-degree clockwise rotation. Since this
reasoning applies to every valid pair of indices (r,c), every element
reaches its required position.

The transpose loop also preserves every value: it only exchanges two
positions. Row reversal does the same within each row. No value is
created or discarded, and each operation is an involution, meaning
applying the same operation twice restores the previous arrangement.

The algorithm terminates because both nested loops have finite bounds.
The transpose visits a finite upper triangle, and the row loop processes
exactly (n) rows.

## Complexity analysis

Let (n) be the number of rows and columns in the square matrix.

  -----------------------------------------------------------------------
  Operation                                                          Work
  ------------------------------ ----------------------------------------
  Transpose                                              (n(n-1)/2) swaps

  Reverse all rows                     \(n\) row reversals, each touching
                                                          (O(n)) elements

  Total                                                    (O(n\^2)) time
  -----------------------------------------------------------------------

The transpose performs one swap for every pair above the diagonal.
Reversing one row takes (O(n)) time, and doing that for all (n) rows
also takes (O(n\^2)) time.

**Time complexity:** (O(n\^2)).

**Auxiliary space:** (O(1)). The implementation uses a fixed number of
scalar variables and mutates the existing matrix. The row reversal
methods do not allocate replacement rows.

The matrix itself occupies (O(n\^2)) storage, but that is input storage,
not additional auxiliary space.

## Edge cases worth checking

  ---------------------------------------------------------------------------------------------------
  Input                                 Expected result                       Reason
  ------------------------------------- ------------------------------------- -----------------------
  `[[1]]`                               `[[1]]`                               A 1 by 1 matrix has no
                                                                              off-diagonal pair and
                                                                              its only row is
                                                                              unchanged.

  `[[1, 2], [3, 4]]`                    `[[3, 1], [4, 2]]`                    The smallest
                                                                              non-trivial square
                                                                              matrix exercises both
                                                                              passes.

  `[[1, 2, 3], [4, 5, 6], [7, 8, 9]]`   `[[7, 4, 1], [8, 5, 2], [9, 6, 3]]`   The standard example
                                                                              checks the full
                                                                              transformation.

  Matrix with repeated values           Values remain in their rotated        The algorithm relies on
                                        positions                             indices, not value
                                                                              uniqueness.
  ---------------------------------------------------------------------------------------------------

The problem guarantees a square matrix, so the implementation does not
need to validate that every row has the same length. It also does not
need a special branch for `n == 1`; the loop bounds already handle it.

A common mistake is to transpose the matrix by swapping every ((i,j))
with ((j,i)) for all columns. That visits both sides of the diagonal, so
every pair is swapped twice and the matrix returns to its original
arrangement before row reversal. Restricting the inner loop to `j > i`
avoids this.

Another mistake is to reverse columns after transposition. That produces
a different orientation. For a clockwise rotation, reverse rows after
the transpose.

## Alternative: reverse rows and then transpose

There is another valid decomposition for a clockwise rotation: reverse
the order of the rows, then transpose the matrix. Both operations can be
done in place and have the same (O(n\^2)) time and (O(1))
auxiliary-space bounds.

The supplied implementation uses transpose followed by row reversal.
Keep the order consistent with the chosen decomposition; mixing one
operation from each sequence can produce a counter-clockwise rotation or
a reflection.

## Interview follow-up

**How would you rotate the matrix 90 degrees counter-clockwise?**

One in-place decomposition is to transpose the matrix and then reverse
the order of the rows. Another is to reverse each row first and then
transpose. The index mapping for counter-clockwise rotation is:

\[ (r,c) `\rightarrow `{=tex}(n-1-c,r) \]

**Can this be done with one pass?**

A layer-by-layer four-way cycle can rotate four cells at a time around
each square layer. It still takes (O(n\^2)) time and (O(1)) auxiliary
space, but the index arithmetic and update ordering are more involved.
The two-pass method is easier to verify and maintain.

**Why is a second matrix not necessary?**

The transpose exchanges symmetric pairs in place. Row reversal also
swaps elements in place. Both transformations preserve the existing
matrix allocation.

## References

-   [LeetCode 48: Rotate
    Image](https://leetcode.com/problems/rotate-image/)
-   [Kotlin solution repository](https://github.com/synchz/leetcode)
-   [Python solution repository](https://github.com/synchz/leetcode)

The source filenames used for this problem are
`kotlin/0048-rotate-image.kt` and `python/0048-rotate-image.py`. The
code blocks above are the supplied implementations.

------------------------------------------------------------------------

*This walkthrough explains the in-place transpose-and-reverse approach.
The article's diagrams are original programmatically rendered
illustrations of the same 3 by 3 example, not screenshots or benchmark
evidence.*
