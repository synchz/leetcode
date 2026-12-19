---
title: "LeetCode 73: Set Matrix Zeroes"
source: article.md
---

**Medium · Top Interview 150 · Matrix · In-place marking**

Problem: [73. Set Matrix Zeroes](https://leetcode.com/problems/set-matrix-zeroes/)  
Kotlin: [`kotlin/0073-set-matrix-zeroes.kt`](https://github.com/synchz/leetcode/blob/main/kotlin/0073-set-matrix-zeroes.kt)  
Python: [`python/0073-set-matrix-zeroes.py`](https://github.com/synchz/leetcode/blob/main/python/0073-set-matrix-zeroes.py)

![Cover: Set Matrix Zeroes using the first row and first column as in-place markers](assets/cover.png)

## The constraint that changes the solution

Given an `m x n` integer matrix, every cell that is originally `0` requires its entire row and column to become zero. The matrix must be modified in place.

For example:

```text
Input:
[
  [1, 1, 1],
  [1, 0, 1],
  [1, 1, 1]
]

Output:
[
  [1, 0, 1],
  [0, 0, 0],
  [1, 0, 1]
]
```

The important word is *originally*. A zero written by the algorithm must not be mistaken for an input zero that creates another row or column to clear.

The constraints are:

- `m == matrix.length`
- `n == matrix[0].length`
- `1 <= m, n <= 200`
- Each value is a signed 32-bit integer.

The matrix is non-empty, so reading `matrix[0]` is valid. The task requires an in-place update and asks whether the extra space can be constant. See the [official problem statement](https://leetcode.com/problems/set-matrix-zeroes/description/).

## Why changing cells immediately is unsafe

A direct implementation might find a zero and immediately clear its row and column. That changes cells that the scan has not inspected yet.

Consider this matrix:

```text
[
  [1, 2, 3],
  [4, 0, 6],
  [7, 8, 9]
]
```

Clearing row `1` and column `1` creates additional zeros. If the scan later treats those new zeros as original input, it can incorrectly clear rows and columns that were never selected by an original zero.

We need to separate two kinds of information:

1. Which rows and columns must eventually become zero.
2. Which zeros were present before any mutation.

There are two common ways to do that.

## The progression: copy, mark arrays, then reuse the matrix

### 1. Copy the matrix

Keep the original matrix unchanged while writing the result into a second matrix. This is easy to reason about, but it requires `O(mn)` additional space.

### 2. Use row and column marker arrays

Create a Boolean array of length `m` and another of length `n`. In the first pass, record the rows and columns containing an original zero. In the second pass, write zero whenever either marker is set.

This takes `O(mn)` time and `O(m + n)` auxiliary space. It avoids cascading writes, but the marker arrays still grow with the input dimensions.

### 3. Store the markers inside the input

The first row can store the marker for each column. The first column can store the marker for each row.

For an original zero at `(i, j)` where both indices are greater than zero, write:

```text
matrix[i][0] = 0
matrix[0][j] = 0
```

The cell at the start of the row records that row `i` must be cleared. The cell at the top of the column records that column `j` must be cleared.

The matrix now contains the marker information without allocating row or column arrays.

There is one complication: the first row and first column are also ordinary parts of the input. Their marker cells overlap at `matrix[0][0]`, so that single cell cannot independently represent both original states.

The solution is to save those states in two Boolean variables before writing any markers:

- `firstRow`: did the original first row contain a zero?
- `firstCol`: did the original first column contain a zero?

These flags preserve the information that the marker area itself cannot safely retain.

## The algorithm and its update order

The implementation uses four phases. The order is important.

### Phase 1: Record the original first row and first column

Compute both flags before changing the matrix.

```kotlin
val firstRow = matrix[0].any { it == 0 }
val firstCol = (0 until m).any { matrix[it][0] == 0 }
```

The Python version uses `any` over generators. Both checks inspect at most `n + m` values.

### Phase 2: Mark rows and columns using the interior

Scan only indices `i >= 1` and `j >= 1`.

Whenever `matrix[i][j]` is zero, set `matrix[i][0]` and `matrix[0][j]` to zero. Do not clear the row or column yet.

This pass records every required row and column while preserving the original interior values long enough to discover all original zeros.

### Phase 3: Clear the interior using the markers

Scan the interior again. A cell becomes zero when its row marker or its column marker is zero:

```kotlin
if (matrix[i][0] == 0 || matrix[0][j] == 0) {
    matrix[i][j] = 0
}
```

The first row and first column remain untouched during this pass, so their marker values are still available.

### Phase 4: Clear the first row and first column if needed

Only after the interior has consumed the markers do we apply `firstRow` and `firstCol`.

If `firstRow` is true, clear every cell in row zero. If `firstCol` is true, clear every cell in column zero.

This ordering prevents the final cleanup from destroying markers before they have been used.

## Walkthrough: follow the markers

Use this matrix to see both marker writes and the later clearing pass:

```text
Initial matrix

       c0  c1  c2  c3
r0      1   2   3   4
r1      5   0   7   8
r2      9  10  11   0
r3     13  14  15  16
```

The original first row and first column contain no zeros, so `firstRow = false` and `firstCol = false`.

During the first scan, the zero at `(1, 1)` marks row `1` and column `1`. The zero at `(2, 3)` marks row `2` and column `3`.

After marking:

```text
       c0  c1  c2  c3
r0      1   0   3   0
r1      0   0   7   8
r2      0  10  11   0
r3     13  14  15  16
```

The first column now contains row markers. The first row contains column markers. The interior still contains values that have not yet been cleared.

The second scan uses those markers:

- Row `1` is cleared because `matrix[1][0] == 0`.
- Row `2` is cleared because `matrix[2][0] == 0`.
- Column `1` is cleared because `matrix[0][1] == 0`.
- Column `3` is cleared because `matrix[0][3] == 0`.

Final matrix:

```text
       c0  c1  c2  c3
r0      1   0   3   0
r1      0   0   0   0
r2      0   0   0   0
r3     13   0  15   0
```

The animation in [`assets/flow.gif`](assets/flow.gif) shows the same input, marker writes, interior update and final result. The static fallback is [`assets/flow-static.png`](assets/flow-static.png).

## Kotlin solution

The following is the verified repository implementation.

```kotlin
class Solution {
    fun setZeroes(matrix: Array<IntArray>) {
        val m = matrix.size
        val n = matrix[0].size
        val firstRow = matrix[0].any { it == 0 }
        val firstCol = (0 until m).any { matrix[it][0] == 0 }
        for (i in 1 until m) {
            for (j in 1 until n) {
                if (matrix[i][j] == 0) {
                    matrix[i][0] = 0
                    matrix[0][j] = 0
                }
            }
        }
        for (i in 1 until m) {
            for (j in 1 until n) {
                if (matrix[i][0] == 0 || matrix[0][j] == 0) {
                    matrix[i][j] = 0
                }
            }
        }
        if (firstRow) {
            for (j in 0 until n) matrix[0][j] = 0
        }
        if (firstCol) {
            for (i in 0 until m) matrix[i][0] = 0
        }
    }
}
```

### Kotlin details worth noticing

- `Array<IntArray>` is the LeetCode interface for a mutable two-dimensional integer array.
- `matrix[0].any { it == 0 }` checks the first row without allocating a marker array.
- `(0 until m).any { matrix[it][0] == 0 }` checks the first column. The range excludes `m`, which is the correct upper bound for row indices.
- `1 until m` and `1 until n` intentionally skip the marker row and column.
- `||` is sufficient in the second pass because either marker independently requires the cell to become zero.
- The method returns `Unit`, matching the in-place interface. It does not return a new matrix.

## Python solution

The following is the verified repository implementation.

```python
from typing import List

class Solution:
    def setZeroes(self, matrix: List[List[int]]) -> None:
        m, n = len(matrix), len(matrix[0])
        first_row = any(matrix[0][j] == 0 for j in range(n))
        first_col = any(matrix[i][0] == 0 for i in range(m))
        for i in range(1, m):
            for j in range(1, n):
                if matrix[i][j] == 0:
                    matrix[i][0] = 0
                    matrix[0][j] = 0
        for i in range(1, m):
            for j in range(1, n):
                if matrix[i][0] == 0 or matrix[0][j] == 0:
                    matrix[i][j] = 0
        if first_row:
            for j in range(n):
                matrix[0][j] = 0
        if first_col:
            for i in range(m):
                matrix[i][0] = 0
```

### Python details worth noticing

- `List[List[int]]` describes a list of mutable row lists. The method mutates the supplied object.
- `any(...)` short-circuits as soon as it finds a zero. In the worst case, the flag checks still inspect the full first row and first column.
- `range(1, m)` and `range(1, n)` exclude the marker boundaries, just like the Kotlin ranges.
- The return annotation is `None`, and the function intentionally has no `return` statement.
- The implementation assumes the non-empty matrix guaranteed by the problem constraints.

The two versions follow the same algorithm and phase ordering. Their only meaningful differences are language syntax and collection APIs.

## Correctness argument

We can reason about the algorithm with an invariant over the marker phase and the clearing phase.

### Marker invariant

After the first scan has processed an interior prefix of the matrix:

- `matrix[i][0] == 0` for every processed row `i` that contained an original zero in the processed interior.
- `matrix[0][j] == 0` for every processed column `j` that contained an original zero in the processed interior.
- No marker is removed during this scan.
- The original first-row and first-column zero states remain available in `firstRow` and `firstCol`.

When an original interior zero at `(i, j)` is found, the algorithm sets exactly the row marker `(i, 0)` and column marker `(0, j)`. It does not clear any interior cell. Therefore, it cannot create a new zero that is later mistaken for an original zero during this scan. The invariant is preserved after each processed cell.

At the end of the scan, every interior row and column that needs clearing has a zero marker.

### Clearing correctness

For any interior cell `(i, j)`, the required output is zero exactly when its original row or original column contained a zero.

The marker pass records those conditions in `matrix[i][0]` and `matrix[0][j]`. The second pass sets the cell to zero if either marker is zero. If neither marker is zero, no original zero selected that row or column, so the cell is left unchanged.

The first row and first column are handled separately using their saved original states. Because they are cleared only after the interior pass, they cannot erase marker information early.

Thus every required cell is zero, and every cell not selected by an original zero remains unchanged. The algorithm is correct.

## Complexity analysis

Let `m` be the number of rows and `n` be the number of columns.

| Phase | Work |
|---|---:|
| Check original first row | `O(n)` |
| Check original first column | `O(m)` |
| Mark interior cells | `O((m - 1)(n - 1))` |
| Clear interior cells | `O((m - 1)(n - 1))` |
| Clear first row and column | `O(n + m)` worst case |

Adding the phases gives:

\[
O(m+n+2(m-1)(n-1)) = O(mn)
\]

The matrix is traversed a constant number of times. The auxiliary state consists of two Boolean flags and a fixed number of loop variables.

- **Time:** `O(mn)`
- **Auxiliary space:** `O(1)`
- **Output storage:** none; the input matrix is modified directly.

The `any` checks do not change the asymptotic result. Each performs at most one linear scan over a boundary.

## Edge cases to test

| Input | Expected result | What it checks |
|---|---|---|
| `[[1]]` | `[[1]]` | Single non-zero cell |
| `[[0]]` | `[[0]]` | Single zero cell |
| `[[1, 2, 3]]` | `[[1, 2, 3]]` | One row, no zeros |
| `[[1], [0], [3]]` | `[[0], [0], [0]]` | One column with a zero |
| `[[0, 1], [2, 3]]` | `[[0, 0], [0, 3]]` | First-row and first-column flags |
| `[[1, 2], [3, 0]]` | `[[1, 0], [0, 0]]` | Interior zero |
| `[[0, 1, 2, 0], [3, 4, 5, 2], [1, 3, 1, 5]]` | `[[0, 0, 0, 0], [0, 4, 5, 0], [0, 3, 1, 0]]` | Both first-boundary flags and interior |

The most important boundary case is a zero at `matrix[0][0]`. It means both the first row and first column must be cleared. The two saved flags handle this without asking the shared top-left cell to represent two independent facts.

A matrix with no zeros is also important: no marker is written, both flags are false, and the input remains unchanged.

## Common mistakes

1. **Zeroing rows and columns during the discovery scan.** This allows newly written zeros to influence later decisions.
2. **Using `matrix[0][0]` as the only boundary flag.** The first row and first column can need clearing independently.
3. **Clearing the first row or column before the interior pass.** That destroys markers before the second pass reads them.
4. **Starting the marker scan at index zero.** The first row and column have a separate role and must not be used as ordinary input cells in this pass.
5. **Using a sentinel integer such as `-1`.** The constraints allow negative values, so no arbitrary integer is guaranteed to be absent from the input.
6. **Returning a new matrix.** The expected interface mutates the original matrix and returns no value.

## When this pattern is useful

The broader technique is in-place metadata storage: use part of an input structure to hold state that would otherwise require an auxiliary collection.

It is useful when:

- The input is mutable.
- A small region can store flags for the rest of the structure.
- The original contents of that region can be saved separately or are no longer needed.
- The algorithm has a safe phase boundary between recording metadata and consuming it.

The trade-off is that the algorithm becomes more order-sensitive. The `O(1)` space result is not free: the first row and first column now have two roles, and the implementation must preserve their original meaning until the markers have been consumed.

## Interview follow-ups

**Could you use one Boolean per row and column instead?**  
Yes. Two Boolean arrays make the implementation easier to explain and still run in `O(mn)` time, but require `O(m+n)` auxiliary space.

**Why do we need two flags rather than one?**  
The first row and first column are independent. A zero can appear in one without appearing in the other. Their shared cell cannot encode both facts independently.

**Could the first row and first column be processed in reverse order?**  
The important constraint is that the interior consumes its markers before the boundary is overwritten. Once that dependency is respected, equivalent orderings can work, but the current sequence makes the invariant explicit.

**What if the matrix is immutable?**  
This in-place marker strategy is unavailable. Use auxiliary row and column markers or build a separate result.

## References

- [LeetCode 73: Set Matrix Zeroes](https://leetcode.com/problems/set-matrix-zeroes/)
- [Kotlin implementation in synchz/leetcode](https://github.com/synchz/leetcode/blob/main/kotlin/0073-set-matrix-zeroes.kt)
- [Python implementation in synchz/leetcode](https://github.com/synchz/leetcode/blob/main/python/0073-set-matrix-zeroes.py)

---

*The article explains the repository implementations linked above. The supplied implementations are preserved without algorithmic changes.*
