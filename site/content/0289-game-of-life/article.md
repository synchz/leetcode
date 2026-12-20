---
title: "289. Game of Life: Update the Board Without Losing Its Current State"
cover: cover-game-of-life.png
source: article.md
---

**LeetCode 289 · Medium · Top Interview 150**

![Cover: Game of Life](assets/cover-game-of-life.png)

A cell in Conway's Game of Life is decided by its eight neighbors. The catch is that every cell must be evaluated against the same generation. If you overwrite a cell with its next value and then read that value while processing a neighbor, you have mixed two generations.

The in-place solution uses two bits per cell to hold both generations temporarily. It completes the calculation in two passes, with no second matrix.

## The problem

You receive an `m × n` board. A value of `1` represents a live cell, and `0` represents a dead cell. For every position, inspect the eight surrounding positions, including diagonals, and apply the rules:

- A live cell with fewer than two live neighbors dies.
- A live cell with two or three live neighbors stays alive.
- A live cell with more than three live neighbors dies.
- A dead cell with exactly three live neighbors becomes alive.

All transitions happen simultaneously. Modify the supplied board to represent one next generation, and return nothing.

For example, the first official example is:

```text
Input:
[
  [0, 1, 0],
  [0, 0, 1],
  [1, 1, 1],
  [0, 0, 0]
]

Output:
[
  [0, 0, 0],
  [1, 0, 1],
  [0, 1, 1],
  [0, 1, 0]
]
```

The constraints are `1 <= m, n <= 25`, and every input cell is either `0` or `1`. The important requirement is the simultaneous update. The board must be changed in place, so allocating another `m × n` matrix does not meet the follow-up's constant-extra-space target. [Official problem statement](https://leetcode.com/problems/game-of-life/description/).

## Why a direct update is incorrect

A straightforward implementation counts the live neighbors, decides the next value, and immediately writes it into `board[i][j]`.

That works for the first cell, but it changes the input seen by later cells. Suppose a live cell becomes dead. A neighbor processed afterward would read `0` and undercount its live neighbors, even though that cell was alive in the generation being evaluated. A newly born cell causes the opposite problem: later cells may count it even though it was dead at the start of the generation.

The issue is the order of observation, not the order of the rules. The rules are local, but their inputs must all come from one consistent snapshot.

There are two common alternatives:

1. Copy the original board, read neighbors from the copy, and write results into the original. This is easy to reason about, but it needs `O(mn)` extra space.
2. Keep transition markers in the original board. This avoids a second matrix, but the markers must preserve enough information to distinguish the old state from the new state.

The second option is the one used here.

## Encode two generations in each cell

The input uses only `0` and `1`, so the least significant bit is initially enough to represent the current state. We can temporarily use the next bit to store the next state.

Think of each cell as a two-bit value:

| Stored value | Binary | Current state, bit 0 | Next state, bit 1 |
|---:|:---:|---:|---:|
| `0` | `00` | Dead | Dead |
| `1` | `01` | Alive | Dead |
| `2` | `10` | Dead | Alive |
| `3` | `11` | Alive | Alive |

The current state is read with a bitwise AND:

```text
current = encodedCell & 1
```

The next state is written by setting bit 1:

```text
encodedCell = encodedCell | (nextState << 1)
```

The submitted implementations use direct assignments for the two transitions. A live cell that survives becomes `3`, and a dead cell that is born becomes `2`. Cells whose state does not change remain `0` or `1`.

This is safe because every neighbor count reads only bit 0. Even if a previously visited cell has already been assigned `2` or `3`, its original state is still available:

```kotlin
live += board[x][y] and 1
```

Python uses the equivalent expression:

```python
live += board[x][y] & 1
```

After every cell has been evaluated, a second pass shifts each stored value right by one. That moves the next-state bit into bit 0 and discards the old state.

## Walk through the first example

Start with:

```text
0 1 0
0 0 1
1 1 1
0 0 0
```

The algorithm scans row by row. For each cell, it checks the surrounding offsets from `(-1, -1)` through `(1, 1)`, skipping `(0, 0)`. A neighbor contributes only if its coordinates are inside the board. The maximum number of neighbors is eight, but a corner cell has only three.

Consider the cell at row `1`, column `1` using zero-based indexing. Its neighbors are:

```text
0 1 0
0 X 1
1 1 1
```

There are five live neighbors. The cell itself is dead, so it remains dead. No next-state bit is set, and its encoded value stays `0`.

Now consider row `1`, column `0`. Its neighbors are:

```text
0 1
X 0
1 1
0 0
```

There are three live neighbors. The cell is dead, so it is born. Its stored value changes from `0` to `2`, which is binary `10`. The current-state bit remains zero, so any later neighbor count still treats it as dead in the old generation.

The same rule applies to a live cell. If it has two or three live neighbors, its encoded value becomes `3` (`11`). The low bit remains one, while the high bit records that it survives.

By the end of the first pass, the board contains both generations:

```text
00 00 00
10 00 11
00 11 11
00 10 00
```

Here, `00`, `01`, `10`, and `11` are the two-bit encodings in the table above. The board has not yet been converted to its final visible form. The old generation is still in bit 0.

The second pass shifts every value right once:

```text
00 >> 1 = 0
01 >> 1 = 0
10 >> 1 = 1
11 >> 1 = 1
```

The resulting board is:

```text
0 0 0
1 0 1
0 1 1
0 1 0
```

That matches the expected output.

![Animated flow: Game of Life in-place update](assets/game-of-life-in-place-flow.gif)

The animation shows the initial board, each completed scan row, and the final commit pass. The static fallback is included in the package if a publishing surface does not play GIFs.

## The implementation

Both implementations follow the same sequence:

1. Read the current cell and count live neighbors using bit 0.
2. Store the next state in bit 1 when a transition requires it.
3. Shift every cell right after the entire board has been evaluated.

### Kotlin

Source: [`kotlin/0289-game-of-life.kt`](https://github.com/synchz/leetcode/blob/main/kotlin/0289-game-of-life.kt).

```kotlin
// 289. Game of Life
// https://leetcode.com/problems/game-of-life/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Encode the next state in the same board: bit 2 holds the next state
//   and bit 1 the current one. Count live neighbours using the current bit,
//   then shift every cell right once to get the new board.
//
// Complexity: time O(m*n), space O(1) extra

class Solution {
    fun gameOfLife(board: Array<IntArray>): Unit {
        val m = board.size
        val n = board[0].size
        for (i in 0 until m) {
            for (j in 0 until n) {
                var live = 0
                for (di in -1..1) {
                    for (dj in -1..1) {
                        if (di == 0 && dj == 0) continue
                        val x = i + di
                        val y = j + dj
                        if (x in 0 until m && y in 0 until n) {
                            live += board[x][y] and 1
                        }
                    }
                }
                if (board[i][j] == 1 && (live == 2 || live == 3)) {
                    board[i][j] = 3
                } else if (board[i][j] == 0 && live == 3) {
                    board[i][j] = 2
                }
            }
        }
        for (i in 0 until m) {
            for (j in 0 until n) {
                board[i][j] = board[i][j] shr 1
            }
        }
    }
}
```

`board[x][y] and 1` extracts the old state from a neighbor. The assignment to `3` means the live cell survives, while assignment to `2` marks a birth. There is no need to write an explicit marker for deaths or cells that remain dead because their next-state bit is already zero.

The final `shr 1` pass commits the next generation. Kotlin's `Int` bitwise `and` and shift operators operate on the stored integer value. The board is an array of `IntArray` rows, and the method mutates it directly.

### Python

Source: [`python/0289-game-of-life.py`](https://github.com/synchz/leetcode/blob/main/python/0289-game-of-life.py).

```python
# 289. Game of Life
# https://leetcode.com/problems/game-of-life/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Encode the next state in the same board: bit 2 holds the next state
#   and bit 1 the current one. Count live neighbours using the current bit,
#   then shift every cell right once to get the new board.
#
# Complexity: time O(m*n), space O(1) extra

from typing import List

class Solution:
    def gameOfLife(self, board: List[List[int]]) -> None:
        m, n = len(board), len(board[0])
        for i in range(m):
            for j in range(n):
                live = 0
                for di in (-1, 0, 1):
                    for dj in (-1, 0, 1):
                        if di == 0 and dj == 0:
                            continue
                        x, y = i + di, j + dj
                        if 0 <= x < m and 0 <= y < n:
                            live += board[x][y] & 1
                if board[i][j] == 1 and live in (2, 3):
                    board[i][j] = 3
                elif board[i][j] == 0 and live == 3:
                    board[i][j] = 2
        for i in range(m):
            for j in range(n):
                board[i][j] >>= 1
```

Python's `& 1` and `>>= 1` perform the same bit operations. The loops and update order intentionally match the Kotlin version. `List[List[int]]` describes the judge interface, and the method mutates the nested list rather than returning a new board.

## Why the algorithm is correct

The key invariant is:

**Before the second pass begins, bit 0 of every cell still equals its state in the original generation, and bit 1 equals the state calculated for the next generation.**

Initially, every input value is `0` or `1`, so bit 0 contains the original state and bit 1 is zero.

During the first pass, each neighbor contributes `board[x][y] & 1`. Assigning `2` or `3` changes bit 1 but does not change bit 0. Therefore, every cell is evaluated using the original generation, regardless of which cells have already been visited.

The transition assignments implement the rules exactly. A live cell receives `3` only when its live-neighbor count is two or three. A dead cell receives `2` only when its count is exactly three. All other cells keep a zero in bit 1, which represents a dead next state.

Once every cell has been processed, the invariant holds for the entire board. Shifting right extracts bit 1 into the ordinary `0` or `1` representation. Every cell is committed from the already-calculated next state, so the final board is exactly one simultaneous generation later.

The loops are finite: the first pass visits each cell and examines a fixed eight offsets, and the second pass visits each cell once. The method therefore terminates after a bounded amount of work.

## Complexity

Let `m` be the number of rows and `n` the number of columns.

| Work | Cost |
|---|---:|
| Visit every cell in the first pass | `O(mn)` |
| Inspect at most eight neighbors per cell | `O(8mn) = O(mn)` |
| Shift every cell in the second pass | `O(mn)` |
| Total time | `O(mn)` |
| Auxiliary space | `O(1)` |

The eight-neighbor loop has a constant upper bound, so it does not add another input-dependent factor. The algorithm stores only a few integer variables (`m`, `n`, indices, coordinates, and the live-neighbor count). It does not allocate a second board, a direction list, or a collection proportional to the input.

The input board itself is not auxiliary space. The algorithm temporarily uses values from `0` through `3` inside that existing storage.

## Boundary conditions and common mistakes

**Corners and edges have fewer neighbors.** Always check both coordinates before reading a neighbor. Do not assume every cell has eight valid neighbors.

**Skip the cell itself.** The nested offset loops include `(0, 0)`. Without the explicit skip, a live cell counts itself as a neighbor and the rules are applied incorrectly.

**Read the low bit, not the whole encoded value.** A value of `3` means the cell is currently alive and will remain alive. A value of `2` means it is currently dead and will become alive. Counting either full value as a simple integer state is wrong. `& 1` extracts only the current generation.

**Do not shift during the first pass.** Shifting a cell as soon as it is processed destroys its old state. A neighbor visited later could then read the next generation by mistake. Keep the commit pass separate.

**Do not confuse the bit positions.** Bit 0 stores the current state. Bit 1 stores the next state. The final right shift promotes bit 1 into bit 0.

The supplied interface assumes a non-empty rectangular board, as guaranteed by the problem constraints. If you were turning this into a general-purpose function, you would need to decide how to handle an empty board and potentially ragged rows before reading `board[0]`.

## What about an infinite board?

The problem's follow-up asks what happens when a finite array represents an infinite grid and live cells approach its boundary. The implementation above follows the stated finite-board rules: positions outside the array are not counted.

An unbounded simulation needs a different representation. One practical option is to store only live coordinates in a set. For each generation, count neighbors around the live coordinates and evaluate the cells that could change. A sparse representation avoids allocating an enormous mostly-dead matrix, but its cost depends on the active population and its neighborhood. It also needs explicit rules for how the simulation stores and advances generations.

That is a separate modeling decision. The two-bit technique solves the in-place update requirement for the finite matrix supplied by this problem.

## When to use this pattern

This approach is useful when all of the following are true:

- The input values leave unused bits or unused marker values available.
- The next state can be represented in the same storage without losing the old state.
- Every decision must read a consistent snapshot of the original data.
- A final pass can convert the temporary representation back to the required format.

The important part is not bit manipulation by itself. It is the invariant that separates reading the old generation from writing the next one. The same reasoning appears in matrix transformations and other in-place simulations where updates depend on neighboring values.

## References

- [LeetCode 289: Game of Life](https://leetcode.com/problems/game-of-life/description/)
- [Kotlin implementation in synchz/leetcode](https://github.com/synchz/leetcode/blob/main/kotlin/0289-game-of-life.kt)
- [Python implementation in synchz/leetcode](https://github.com/synchz/leetcode/blob/main/python/0289-game-of-life.py)
