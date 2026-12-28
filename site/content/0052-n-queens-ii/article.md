---
title: "N-Queens II: Count the boards without building them"
cover: lc52-cover.png
source: article.md
---

LeetCode 52 asks for a number. The related N-Queens problem asks for every valid board. That change in the return type matters: we can count each complete placement without constructing or copying a chessboard.

## What are we counting?

Given an integer `n`, place exactly `n` queens on an `n × n` chessboard. No two queens may share a row, column or diagonal. Return the number of distinct valid placements.

For `n = 4`, the answer is `2`. Using zero-based column indices, the two placements are `[1, 3, 0, 2]` and `[2, 0, 3, 1]`. Each position in the list represents a row.

The problem is rated Hard, and the constraint is `1 <= n <= 9`. The function returns an integer, not a collection of boards.

## Why search one row at a time?

A valid arrangement must have exactly one queen in every row. If two queens occupied the same row, they would attack each other. If a row were empty, another row would need two queens to fit all `n` queens.

This lets us reduce the search to a choice of column for each row.

A straightforward approach tries all `n^n` column sequences and validates each complete placement by comparing every pair of queens. But if queens in the first two rows already attack each other, filling the remaining rows cannot repair that conflict.

Instead, check each placement before descending to the next row. A failed condition removes the entire branch from the search. This is backtracking: choose a candidate, explore the choices that remain, then undo the candidate to explore a different branch.

## Detect attacks without scanning the board

For zero-based coordinates `(row, col)`, two queens attack each other if their columns match, if their row minus column values match, or if their row plus column values match. We do not need to check rows because the recursion enforces one queen per row.

| State | Index | Array length |
|---|---|---|
| `cols` | `col` | `n` |
| `diag` | `row - col + n - 1` | `2*n - 1` |
| `anti` | `row + col` | `2*n - 1` |

The offset `n - 1` makes the first diagonal index nonnegative. Both diagonal arrays have indices from `0` through `2*n - 2`.

For example, on a 4 × 4 board, a queen at `(0, 1)` marks `cols[1]`, `diag[2]` and `anti[1]`. The square `(1, 2)` also has diagonal index `2`, so it is unavailable even though column 2 is free. The square `(1, 0)` shares anti-diagonal index 1.

Checking all three markers takes constant time. That saves us from comparing the new candidate with every queen already placed.

## Walk through n = 4

Start with all markers false and `count = 0`. The recursion scans columns from 0 to 3 at each row. The lists below are a teaching aid; neither implementation stores them.

| Action | Columns chosen by row | Count |
|---|---|---:|
| Place at row 0, column 0, then row 1, column 2 | [0, 2] | 0 |
| Row 2 has no legal candidate; undo row 1 | [0] | 0 |
| Try row 1, column 3, then row 2, column 1 | [0, 3, 1] | 0 |
| Row 3 has no legal candidate; undo this branch | [] | 0 |
| Place at row 0, column 1, then row 1, column 3 | [1, 3] | 0 |
| Place at row 2, column 0 | [1, 3, 0] | 0 |
| Place at row 3, column 2; reach row 4 | [1, 3, 0, 2] | 1 |
| Undo and continue until the next complete placement | [2, 0, 3, 1] | 2 |
| Exhaust the remaining branches | [] | 2 |

At the state `[1, 3, 0]`, which column can row 3 use? Columns 0, 1 and 3 are occupied. Column 2 has `d = 4` and `a = 5`, neither of which is occupied.

After marking those indices, the next call receives `row = 4`. All four queens have been placed, so it increments the count and returns.

![Animated backtracking flow for n = 4, showing candidate checks, queen placement, undo operations, two complete placements and a final count of 2.](assets/lc52-backtracking.gif)

Reaching a solution does not end the search. The caller clears the marks for its last queen, then resumes its loop. Eventually the search returns to an empty board with a count of 2.

## Kotlin implementation

```kotlin
class Solution {
    fun totalNQueens(n: Int): Int {
        val cols = BooleanArray(n)
        val diag = BooleanArray(2 * n - 1)
        val anti = BooleanArray(2 * n - 1)
        var count = 0

        fun backtrack(row: Int) {
            if (row == n) {
                count++
                return
            }
            for (col in 0 until n) {
                val d = row - col + n - 1
                val a = row + col
                if (cols[col] || diag[d] || anti[a]) continue
                cols[col] = true
                diag[d] = true
                anti[a] = true
                backtrack(row + 1)
                cols[col] = false
                diag[d] = false
                anti[a] = false
            }
        }

        backtrack(0)
        return count
    }
}
```

The arrays belong to the outer function, so recursive calls share the same state. Kotlin's local function can update `count` directly.

The call to `backtrack(row + 1)` must happen after setting all three markers. Clearing them happens after that call returns. Reversing this order would either permit conflicting placements or leave a previous branch's markers behind.

## Python implementation

```python
class Solution:
    def totalNQueens(self, n: int) -> int:
        cols = [False] * n
        diag = [False] * (2 * n - 1)
        anti = [False] * (2 * n - 1)
        count = 0

        def backtrack(row: int) -> None:
            nonlocal count
            if row == n:
                count += 1
                return
            for col in range(n):
                d = row - col + n - 1
                a = row + col
                if cols[col] or diag[d] or anti[a]:
                    continue
                cols[col] = diag[d] = anti[a] = True
                backtrack(row + 1)
                cols[col] = diag[d] = anti[a] = False

        backtrack(0)
        return count
```

Python uses lists of Boolean values for the same occupancy state. The chained assignments set or clear all three entries. The declaration `nonlocal count` allows the nested function to reassign the integer in the surrounding function. Without it, `count += 1` would raise an `UnboundLocalError`.

## Time and space complexity

Let `n` be the board dimension.

The straightforward approach that generates every column sequence before checking conflicts has `n^n` candidates. Pairwise validation takes at most O(n²) per candidate, giving an O(n² × n^n) upper bound. Generating one sequence at a time needs O(n) auxiliary space, including its recursion stack.

For the occupancy-array implementation, a valid partial placement of length `k` has at most `n! / (n-k)!` possible column sequences because columns cannot repeat. Diagonal pruning reduces this number further.

There are at most O(n!) recursive calls across all depths: summing those permutation counts gives `n! × (1 + 1/1! + ... + 1/n!)`, which is less than `3 × n!`.

Each nonterminal call scans all `n` columns, including ones that are already occupied. Each check, mark and undo is O(1). A conservative worst-case time upper bound for this exact code is therefore **O(n × n!)**. O(n!) describes the bound on the number of recursive states; treating each state as constant work would omit its column loop. This bound is not a claim that the actual search visits all permutations.

The arrays use `n + 2(2n - 1) = 5n - 2` Boolean entries. The deepest call chain contains `n + 1` calls. Together they require O(n) auxiliary space. The returned integer occupies O(1) space, and no list of solutions is allocated.

## Edge cases and mistakes worth checking

| Input | Expected count | Reason |
|---|---:|---|
| 1 | 1 | A single queen cannot attack another queen. |
| 2 | 0 | Every placement of two queens conflicts. |
| 3 | 0 | No complete legal placement exists. |
| 4 | 2 | The two arrangements shown in the walkthrough. |
| 9 | 352 | Upper end of the supported input range. |

A common mistake is to omit the offset in `row - col + n - 1`. In Kotlin, a negative array index throws an exception. Python interprets negative indices from the end of the list. With this exact array length, consistently using the unshifted difference would still give distinct slots, but the offset makes the indexing explicit and portable. Mixing shifted and unshifted indices would corrupt the state.

A second mistake is to return from the entire search after the first complete placement. That solves an existence problem, not the counting problem. Only the current recursive call should return.

The arrays are a practical choice for the given constraint. They make the invariant visible and keep the implementation easy to review. For larger search spaces, a bitmask can represent used columns and diagonals and iterate only through available positions. That avoids scanning blocked columns, although the search remains combinatorial. Symmetry pruning is another option, provided reflected boards are counted separately and the center column for odd `n` is handled correctly.

## References

- [LeetCode 52. N-Queens II](https://leetcode.com/problems/n-queens-ii/)
- [Kotlin solution](https://github.com/synchz/leetcode/blob/main/kotlin/0052-n-queens-ii.kt)
- [Python solution](https://github.com/synchz/leetcode/blob/main/python/0052-n-queens-ii.py)
