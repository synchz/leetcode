---
title: "Number of Islands (LeetCode 200): Counting Connected Land with Iterative DFS"
cover: lc200-cover.png
source: article.md
---

The important decision in Number of Islands is when to mark a cell as visited. If two neighboring cells can add the same piece of land to the stack, the traversal does unnecessary work. Marking it when it enters the stack avoids that problem.

Once every cell belonging to an island has been marked, the next unvisited land cell must belong to a different island. That gives us a simple way to count connected components without building a separate graph.

## What the problem asks

[LeetCode 200: Number of Islands](https://leetcode.com/problems/number-of-islands/) is a Medium problem. Given a rectangular grid of characters, count the distinct groups of land cells. A `'1'` represents land, and `'0'` represents water. Cells connect through shared horizontal or vertical edges, never through corners.

For example, take the second example from the problem:

```text
grid =
1 1 0 0 0
1 1 0 0 0
0 0 1 0 0
0 0 0 1 1

Output: 3
```

The cell at (2, 2) touches the first group and the last group diagonally. It still forms an island of its own. Coordinates in this article are zero-based.

The grid has between 1 and 300 rows and between 1 and 300 columns. Every cell contains one of the two characters. Therefore, the largest possible grid contains 90,000 cells. The required interface returns a single integer.

## Why counting land cells does not work

The example contains seven land cells, but only three islands. Counting every `1` treats adjacent pieces of the same island as separate groups.

One way to correct this is to start a traversal from every land cell and identify its entire connected group. For example, count a group only when the starting cell is the first cell of that group in row-major order. A fresh visited set lets each traversal find that first cell, but it repeatedly explores the same land. On an all-land grid of N cells, starting a full traversal from every cell requires O(N²) time.

We can avoid repeated traversals by retaining visited information across the scan. A separate Boolean matrix would work. Since the problem permits changing the input grid, we can also replace visited land with water. Both methods allow a later scan to distinguish undiscovered land from cells that are already counted.

## Deriving the iterative DFS solution

Treat each land cell as a vertex in a graph. Its possible edges are the four orthogonal neighbors. There is no need to construct adjacency lists because we can calculate those neighbors directly from a pair of coordinates.

Scan the grid row by row. When `grid[r][c]` is water, move on. Otherwise, increment `count` and start a depth-first search (DFS) from that cell.

The stack holds discovered land cells whose neighbors still need to be examined. Mark a cell as `'0'` immediately before adding it to the stack. When we remove the most recently added cell, check its neighbors in this order: down, up, right, left. Any valid neighbor that is still land is marked and pushed.

Once the stack is empty, the entire connected island has been processed. Continue the original scan where it stopped.

I prefer an explicit stack here because the largest input can contain 90,000 connected land cells. A recursive DFS can reach a depth proportional to the number of cells, which risks exceeding the language runtime's call stack limit.

## Walk through all three islands

The stack is shown from bottom to top, so its rightmost entry is removed next. In the visual, visited cells display `0` with an outline that identifies their original island.

![Animated DFS flowchart showing the grid, scan position, stack, and count until all three islands are consumed](assets/lc200-dfs-flow.gif)

At (0, 0), the scan finds land. Set `count = 1`, mark the cell as water, and push (0, 0).

Pop (0, 0). Its down neighbor (1, 0) and right neighbor (0, 1) are land. Mark both before pushing them. The stack is now `[(1, 0), (0, 1)]`.

Which cell gets popped next? Since this is a stack, (0, 1) comes out first. It discovers (1, 1). When (1, 1) subsequently checks (1, 0), that cell is already marked as water even though it is still waiting on the stack. It is not added again.

| Step | Stack after processing | Count |
|---|---|---:|
| Discover (0, 0) | [(0,0)] | 1 |
| Pop (0, 0) | [(1,0), (0,1)] | 1 |
| Pop (0, 1) | [(1,0), (1,1)] | 1 |
| Pop (1, 1) | [(1,0)] | 1 |
| Pop (1, 0) | [] | 1 |
| Discover and pop (2, 2) | [] | 2 |
| Discover (3, 3) | [(3,3)] | 3 |
| Pop (3, 3) | [(3,4)] | 3 |
| Pop (3, 4) | [] | 3 |

After processing the first group, the row-by-row scan skips its four marked cells. It reaches (2, 2), the second island. The last group starts at (3, 3), and its traversal also marks (3, 4).

At the end of the scan, all grid cells contain water and `count` is 3.

## Kotlin implementation

```kotlin
// 200. Number of Islands
// https://leetcode.com/problems/number-of-islands/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Scan the grid. Each unvisited land cell starts a new island: count it, then flood
//   fill its connected land with an iterative stack, marking cells as water in place
//   so nothing is visited twice.
//
// Complexity: O(m*n) time, O(m*n) space in the worst case

class Solution {
    fun numIslands(grid: Array<CharArray>): Int {
        val rows = grid.size
        val cols = grid[0].size
        var count = 0
        val dirs = arrayOf(intArrayOf(1, 0), intArrayOf(-1, 0), intArrayOf(0, 1), intArrayOf(0, -1))
        for (r in 0 until rows) {
            for (c in 0 until cols) {
                if (grid[r][c] != '1') continue
                count++
                grid[r][c] = '0'
                val stack = ArrayDeque<IntArray>()
                stack.addLast(intArrayOf(r, c))
                while (stack.isNotEmpty()) {
                    val cur = stack.removeLast()
                    for (d in dirs) {
                        val nx = cur[0] + d[0]
                        val ny = cur[1] + d[1]
                        if (nx in 0 until rows && ny in 0 until cols && grid[nx][ny] == '1') {
                            grid[nx][ny] = '0'
                            stack.addLast(intArrayOf(nx, ny))
                        }
                    }
                }
            }
        }
        return count
    }
}
```

The `dirs` array stores the four row and column offsets. Each stack entry is an `IntArray` containing two coordinates. `addLast` and `removeLast` implement last-in, first-out behavior on Kotlin's `ArrayDeque`.

The range checks must come before reading `grid[nx][ny]`. Kotlin's short-circuiting `&&` prevents the array access when either index is outside the grid. Notice that Kotlin uses character literals such as `'1'`, not the integer 1.

## Python implementation

```python
from typing import List

# 200. Number of Islands
# https://leetcode.com/problems/number-of-islands/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Scan the grid. Each unvisited land cell starts a new island: count it, then flood
#   fill its connected land with an iterative stack, marking cells as water in place
#   so nothing is visited twice.
#
# Complexity: O(m*n) time, O(m*n) space in the worst case

class Solution:
    def numIslands(self, grid: List[List[str]]) -> int:
        rows, cols = len(grid), len(grid[0])
        count = 0
        for r in range(rows):
            for c in range(cols):
                if grid[r][c] != "1":
                    continue
                count += 1
                grid[r][c] = "0"
                stack = [(r, c)]
                while stack:
                    x, y = stack.pop()
                    for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                        if 0 <= nx < rows and 0 <= ny < cols and grid[nx][ny] == "1":
                            grid[nx][ny] = "0"
                            stack.append((nx, ny))
        return count
```

Python uses a list of coordinate tuples as its stack. `append()` adds an entry to the end, and `pop()` removes the last entry. The chained comparisons check boundaries before indexing the grid.

The import makes the type annotation usable outside LeetCode's environment. The traversal logic is identical to the Kotlin implementation.

## Why the algorithm is correct

Consider the invariant just before the scan starts a new island: every previously counted island has been completely marked as water, and no land cell from a different island has been changed.

When we find an unmarked land cell, it cannot belong to any previously counted island, by the invariant. Incrementing `count` therefore accounts for a new group.

Every cell inserted during DFS is connected to the starting cell by a path of land. The traversal cannot cross water or take a diagonal step, so it never marks land from another island.

It also cannot miss any part of the current island. Suppose a reachable cell remains unmarked when the stack becomes empty. Along a path from the starting point to that cell, consider the first unmarked cell. Its predecessor was discovered and eventually popped. During that pop, the algorithm checked the unmarked neighbor and would have marked and pushed it. This is a contradiction.

Every pushed cell is marked first, so it can be pushed only once. The finite grid guarantees that the traversal terminates. The invariant is restored before the scan continues. When all positions have been inspected, no uncounted island remains, and `count` equals the number of connected components.

## Time and space complexity

Let m be the number of rows, n the number of columns, and N = m × n.

The outer loop inspects N cells. Even if a cell has already been marked by DFS, the scan checks it once. Each original land cell enters and leaves the stack at most once, and each pop checks exactly four possible neighbors.

The stack operations have amortized O(1) cost, so the traversal and scan together require O(m × n) time in the worst case. Array and list capacity growth is included in that amortized bound. Any algorithm must inspect every cell in the worst case to rule out an isolated island somewhere in the grid.

The explicit stack may hold O(m × n) coordinate pairs in the worst case. Both Kotlin's two-element arrays and Python's two-element tuples use constant space per entry. Replacing land with water removes the need for a separate visited matrix, but it does not eliminate this stack cost. The single integer output requires O(1) space.

| Approach | Worst-case time | Auxiliary space | Changes input? |
|---|---|---|---|
| Repeated DFS from every land cell with fresh visited state | O(N²) | O(N) | No |
| Recursive DFS with in-place marking | O(N) | O(N) call stack | Yes |
| Iterative DFS with in-place marking | O(N) | O(N) explicit stack | Yes |
| Iterative DFS with separate visited matrix | O(N) | O(N) | No |
| BFS with in-place marking | O(N) | O(N) upper bound | Yes |

## Edge cases to check

| Input (one string per row) | Expected islands | Reason |
|---|---:|---|
| ["0"] | 0 | No land |
| ["1"] | 1 | Single land cell |
| ["11", "11"] | 1 | A fully connected block |
| ["10", "01"] | 2 | Touching corners do not connect |
| ["10101"] | 3 | Separate groups in one row |
| ["1", "0", "1"] | 2 | Separate groups in one column |
| A 300 by 300 all-land grid | 1 | One large component |
| A 300 by 300 alternating checkerboard | 45,000 | Every land cell is isolated |

An empty grid is outside the stated constraints. Both repository implementations assume at least one row and one column.

## Common mistake: marking on pop

In the example, (1, 0) is still pending when (1, 1) checks its neighbors. If the algorithm marks a cell only when popping it, (1, 0) may be added again before its original stack entry is processed.

A carefully written implementation that skips already visited entries on pop can still produce the correct count, but it allows redundant stack entries and processing checks. Marking on push prevents duplication at the source and makes the invariant easier to explain.

## When to choose BFS instead

Breadth-first search can solve the same problem by replacing the stack with a queue. Each newly discovered cell must still be marked before enqueueing. BFS processes cells in increasing distance from the island's starting point, but distance does not affect the number of islands.

If the caller needs the original grid again, use a separate visited matrix instead of changing land to water. Copying the grid is another option, though it also costs O(m × n) time and space.

The same connected-component pattern can be adapted to find the largest island by incrementing an area counter for each discovered cell. If the task instead allows diagonal connections, extend the neighbor offsets to include all eight directions.

## References

- [LeetCode 200: Number of Islands](https://leetcode.com/problems/number-of-islands/)
- [Kotlin solution](https://github.com/synchz/leetcode/blob/main/kotlin/0200-number-of-islands.kt)
- [Python solution](https://github.com/synchz/leetcode/blob/main/python/0200-number-of-islands.py)
