---
title: "LeetCode 36: Valid Sudoku"
cover: cover.png
source: article.md
---

**Difficulty:** Medium  
**Study list:** Top Interview 150  
**Pattern:** Matrix traversal + hash sets  
**Problem:** [LeetCode 36. Valid Sudoku](https://leetcode.com/problems/valid-sudoku/)

A Sudoku validator does not need to solve the puzzle. It only needs to remember whether each filled digit has already appeared in the three groups that constrain its position: its row, its column, and its 3×3 box.

That observation turns validation into one matrix traversal with three small collections of sets. Each filled cell performs three membership checks and, if it passes, three insertions. The first duplicate ends the scan.

![Valid Sudoku cover](assets/cover.png)

## 1. Understand the requirement

Given a 9×9 board, return `true` when the filled cells obey all three Sudoku rules:

1. A digit from `1` through `9` appears at most once in each row.
2. A digit appears at most once in each column.
3. A digit appears at most once in each 3×3 box.

A dot (`.`) represents an empty cell and does not participate in validation.

The board may be incomplete. It does not need to contain every digit, and it does not need to be solvable. This problem checks only whether the current filled cells violate a rule.

### Example 1

```text
Input:
[
  ["5","3",".",".","7",".",".",".","."],
  ["6",".",".","1","9","5",".",".","."],
  [".","9","8",".",".",".",".","6","."],
  ["8",".",".",".","6",".",".",".","3"],
  ["4",".",".","8",".","3",".",".","1"],
  ["7",".",".",".","2",".",".",".","6"],
  [".","6",".",".",".",".","2","8","."],
  [".",".",".","4","1","9",".",".","5"],
  [".",".",".",".","8",".",".","7","9"]
]

Output: true
```

Every filled digit is unique in its row, column, and box.

### Example 2

Change the first cell of Example 1 from `5` to `8`.

```text
board[0][0] = "8"
Output: false
```

The `8` at row 0, column 0 conflicts with the existing `8` at row 3, column 0. They occupy different rows and different 3×3 boxes, but they share column 0.

**Editorial note:** The official example explanation describes this duplicate as being in the top-left 3×3 box. The coordinates show that it is actually a column duplicate: `(0, 0)` is in the top-left box and `(3, 0)` is in the middle-left box. The expected output is still `false`; the column rule catches it.

### Constraints that shape the solution

- The board always has exactly 9 rows and 9 columns.
- Each cell is either a digit from `1` to `9` or `.`.
- There are only 81 cells, so a direct traversal is enough.
- The key is avoiding repeated scans of the same row, column, or box.

## 2. Start with the direct checks

A straightforward validator could check each row independently, then each column, then each 3×3 box. For each group, it would collect the non-empty digits and reject a repeated value.

That approach is correct, but it revisits cells across separate passes. Each cell belongs to exactly one row, one column, and one box, so we can validate all three constraints at the moment we visit that cell.

The useful state is not the complete contents of each group. We only need to know which digits have appeared so far.

## 3. Track three kinds of state

Create three arrays of nine sets:

- `rows[r]` stores digits already encountered in row `r`.
- `cols[c]` stores digits already encountered in column `c`.
- `boxes[b]` stores digits already encountered in 3×3 box `b`.

For every cell `(r, c)`:

1. Read `ch = board[r][c]`.
2. If `ch` is `.`, skip the cell.
3. Calculate the box index.
4. Try to insert `ch` into its row, column, and box sets.
5. If any insertion reports that the digit already exists, return `false`.

If the scan reaches the end, no duplicate was found and the board is valid.

### Why sets?

A set answers the question “have I seen this digit in this group?” directly. Hash-set membership and insertion take average `O(1)` time.

The Kotlin implementation uses `MutableSet.add`, which returns `false` when the value is already present. The Python implementation checks membership first, then inserts into all three sets. Both express the same invariant.

### Map a cell to its 3×3 box

The board has three box columns and three box rows. Integer division groups row and column coordinates into those regions:

```text
boxRow = r / 3
boxCol = c / 3
boxIndex = boxRow * 3 + boxCol
```

The resulting indices are arranged as:

```text
+---------+---------+---------+
|    0    |    1    |    2    |
+---------+---------+---------+
|    3    |    4    |    5    |
+---------+---------+---------+
|    6    |    7    |    8    |
+---------+---------+---------+
```

For example, cell `(4, 7)` belongs to box:

```text
(4 / 3) * 3 + (7 / 3)
= 1 * 3 + 2
= 5
```

Integer division is important here. In Kotlin, `/` on these integer coordinates truncates to an integer. In Python, `//` performs floor division. Since the coordinates are non-negative, both produce the intended group index.

## 4. Walk through a duplicate

Consider the top-left 3×3 box:

```text
5  3  .
6  .  .
.  9  8
```

The scan visits cells in row-major order.

| Cell | Digit | Row set before | Column set before | Box set before | Decision |
|---|---:|---|---|---|---|
| `(0,0)` | `5` | `{}` | `{}` | `{}` | Add `5` to all three |
| `(0,1)` | `3` | `{5}` | `{}` | `{5}` | Add `3` to all three |
| `(1,0)` | `6` | `{}` | `{5}` | `{5,3}` | Add `6` to all three |
| `(2,1)` | `9` | `{}` | `{3}` | `{5,3,6}` | Add `9` to all three |
| `(2,2)` | `8` | `{}` | `{}` | `{5,3,6,9}` | Add `8` to all three |

Now suppose `(1,1)` contains `5` instead of `.`. The digit is not yet in row 1 or column 1, but it is already in box 0. The box insertion/check detects the duplicate and the function returns `false`.

This is why all three groups must be checked. A duplicate can be isolated to a box even when its row and column are otherwise valid.

![Animated Valid Sudoku traversal](assets/valid-sudoku-flow.gif)

## 5. Kotlin solution

File: [`kotlin/0036-valid-sudoku.kt`](https://github.com/synchz/leetcode/blob/main/kotlin/0036-valid-sudoku.kt)

```kotlin
class Solution {
    fun isValidSudoku(board: Array<CharArray>): Boolean {
        val rows = Array(9) { mutableSetOf<Char>() }
        val cols = Array(9) { mutableSetOf<Char>() }
        val boxes = Array(9) { mutableSetOf<Char>() }
        for (r in 0 until 9) {
            for (c in 0 until 9) {
                val ch = board[r][c]
                if (ch == '.') continue
                val b = (r / 3) * 3 + c / 3
                if (!rows[r].add(ch) || !cols[c].add(ch) || !boxes[b].add(ch)) return false
            }
        }
        return true
    }
}
```

### Important Kotlin details

- `Array(9) { mutableSetOf<Char>() }` creates nine distinct mutable sets. The lambda runs once per element, so each row, column, and box has independent state.
- `add(ch)` both checks and updates a set. It returns `false` when `ch` is already present.
- The `||` expression short-circuits. Once a duplicate is found, later insertions in that condition are not attempted. That is safe because the method returns immediately and discards the local state.
- `continue` ensures that empty cells never enter any set.

The insertion order is row, column, then box. Keep in mind that a failed check may have inserted the digit into an earlier set during that same expression. No rollback is needed because the method exits immediately.

## 6. Python solution

File: [`python/0036-valid-sudoku.py`](https://github.com/synchz/leetcode/blob/main/python/0036-valid-sudoku.py)

```python
from typing import List

class Solution:
    def isValidSudoku(self, board: List[List[str]]) -> bool:
        rows = [set() for _ in range(9)]
        cols = [set() for _ in range(9)]
        boxes = [set() for _ in range(9)]
        for r in range(9):
            for c in range(9):
                ch = board[r][c]
                if ch == '.':
                    continue
                b = (r // 3) * 3 + c // 3
                if ch in rows[r] or ch in cols[c] or ch in boxes[b]:
                    return False
                rows[r].add(ch)
                cols[c].add(ch)
                boxes[b].add(ch)
        return True
```

### Important Python details

- `[set() for _ in range(9)]` creates nine independent sets. Avoid `[set()] * 9`, which would repeat references to the same mutable set.
- The membership checks happen before insertion. This makes the duplicate decision explicit and prevents partial updates on a failing cell.
- `//` is floor division and maps coordinates to the correct 3×3 region.
- `List[List[str]]` matches the LeetCode interface used by this repository.

The two implementations differ slightly in how they combine checking and insertion, but they maintain the same logical state.

## 7. Correctness

The algorithm maintains this invariant before processing each cell `(r, c)`:

> Each set contains exactly the filled digits already visited in its corresponding row, column, or 3×3 box, provided no duplicate has been found in that group.

**Initialization.** All sets are empty before the first cell. No filled digit has been visited, so the invariant holds.

**Maintenance.** Empty cells are skipped and do not change any set. For a filled cell, the algorithm checks its digit against the three groups it belongs to. If the digit is already present in any group, the board violates a Sudoku rule and returning `false` is correct. Otherwise, the digit is inserted into all three sets. The sets now include the current cell and the invariant continues to hold for the next cell.

**Termination.** The nested loops visit every one of the 81 cells unless a duplicate causes an earlier return. If the loops finish, every filled cell was added without violating any of its three constraints. Therefore, the board is valid and returning `true` is correct.

The method does not prove that the board has a solution. It proves only that no currently filled digit conflicts with another filled digit in the same row, column, or box.

## 8. Complexity analysis

Let `R` be the number of rows, `C` the number of columns, and `F` the number of filled cells. For this problem, `R = C = 9` and `F` is at most 81.

| Operation | Cost |
|---|---:|
| Initialize row, column, and box sets | `O(R + C + 9)` |
| Visit every cell | `O(R × C)` |
| Hash-set lookup or insertion | Average `O(1)` |
| Total time | `O(R × C)` average |
| Auxiliary space | `O(R × 9 + C × 9 + 9 × 9)` |

For the fixed 9×9 board, this is `O(81)` time and `O(81)` auxiliary space, which are both constant with respect to the fixed problem size. More generally, for an `N×N` generalized board with `N` a perfect square and `N` possible symbols, the state uses `O(N²)` space and the traversal takes average `O(N²)` time.

Hash-set operations have expected average constant-time behavior, not a strict worst-case guarantee. The sets hold at most nine distinct valid digits each, so their maximum size is tightly bounded by the problem constraints.

The board is not copied or modified. The auxiliary sets are the only additional storage.

## 9. Edge cases worth checking

| Case | Expected result | Reason |
|---|---|---|
| Completely empty board | `true` | No filled cells can conflict |
| One filled digit | `true` | No duplicate exists |
| Same digit twice in one row | `false` | Row constraint is violated |
| Same digit twice in one column | `false` | Column constraint is violated |
| Same digit twice in one box, different rows and columns | `false` | Box constraint is violated |
| Valid partial board | `true` | Empty cells are allowed |
| Valid but unsolvable partial board | `true` | Solvability is outside this problem |

## 10. Common mistakes

**Checking only rows and columns.** Two equal digits can occupy different rows and columns while still sharing a 3×3 box. Track the box as a third independent constraint.

**Using the wrong box formula.** `(r / 3) * 3 + c / 3` maps each cell to one of nine boxes. Omitting the multiplication by 3 in the row-group term causes collisions between box rows.

**Sharing one mutable set across all groups.** In Python, `[set()] * 9` creates nine references to the same set. Use a comprehension so each group gets its own set.

**Treating `.` as a digit.** Empty cells do not participate in Sudoku constraints. Skip them before checking or inserting.

**Trying to solve the puzzle.** Backtracking and candidate selection are unnecessary. The task is validation, not completion.

**Assuming a valid board is solvable.** A board can satisfy all current duplicate rules and still have no possible completion. This method intentionally does not search for one.

## 11. Interview follow-ups

- **Could you use boolean arrays instead of sets?** Yes. Since the only legal symbols are `1` through `9`, a fixed boolean table can track each digit in each row, column, and box. That avoids hashing and makes the state size explicit.
- **Could you use bitmasks?** Yes. Assign one bit to each digit and test/set it with bit operations. This is compact, but it adds bit-manipulation detail without changing the asymptotic complexity.
- **Can the scan stop early?** Yes. The first duplicate proves invalidity, so returning immediately is correct.
- **Can validation be parallelized?** The row, column, and box checks can be organized as independent validation passes, but for 81 cells the coordination cost is not worthwhile. The single-pass approach is simpler.
- **What changes for a generalized Sudoku?** Parameterize the board size and box width, then size the tracking structures accordingly. The box index becomes `(r / boxWidth) * boxWidth + c / boxWidth`.

## 12. Takeaway

The useful pattern is to turn a global uniqueness rule into local membership checks. Each cell belongs to a small, fixed set of groups. Record what each group has seen, check before accepting a new value, and stop as soon as a constraint fails.

This pattern appears in matrix validation, duplicate detection across partitions, and problems where each item participates in multiple independent uniqueness domains.

## References

- [LeetCode 36: Valid Sudoku](https://leetcode.com/problems/valid-sudoku/)
- [Kotlin solution in synchz/leetcode](https://github.com/synchz/leetcode/blob/main/kotlin/0036-valid-sudoku.kt)
- [Python solution in synchz/leetcode](https://github.com/synchz/leetcode/blob/main/python/0036-valid-sudoku.py)

---

*The implementations above preserve the verified repository code. The article explains their behavior without claiming benchmark results or execution evidence.*
