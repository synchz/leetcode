---
title: "LeetCode 79: Word Search with Backtracking and Cell Restoration"
cover: lc79-cover.png
source: article.md
---

A search can reach the same cell through two different paths. In Word Search, whether that cell remains available depends on the path you are currently exploring. A single visited array that stays marked for the entire search will discard valid possibilities.

The solution is depth-first search (DFS) with backtracking. Each recursive call owns a temporary change to the grid and restores it before returning.

## The problem

Given a rectangular character grid and a target word, determine whether you can spell the word by moving between horizontally or vertically adjacent cells. You cannot visit the same cell twice within one spelling path. Return a Boolean, not the path itself.

Consider the second example from [LeetCode 79](https://leetcode.com/problems/word-search/):

```text
board = [
    [A, B, C, E],
    [S, F, C, S],
    [A, D, E, E]
]
word = "SEE"
output = true
```

The grid contains 1 to 6 rows and columns, the word has 1 to 15 characters, and both inputs use uppercase and lowercase English letters. Matching is case sensitive.

The critical constraint is cell reuse. Two occurrences of the same letter are fine if they come from different cells.

## Deriving the search

One straightforward approach is to enumerate every simple path of the required length, build its string, and compare that string with the word. This wastes work when a path already disagrees with the first or second character.

Instead, compare the next character as soon as you reach a cell. An invalid prefix cannot become a valid complete word, regardless of which cells you visit next.

BFS can also enumerate paths, but a queue containing only coordinates and a word index is insufficient. Each state needs its own visited history. Copying or retaining those histories increases memory use. For this Boolean search, DFS is a better fit because it explores one candidate path at a time and needs only the active call stack.

Define `dfs(r, c, i)` as a search for the remaining suffix starting at `word[i]`, with `(r, c)` as the next candidate cell.

- If `i == word.length`, every letter has been matched. Return true.
- If the coordinates are outside the grid or the character differs, return false.
- Otherwise, save the character, replace it with `#`, and try the four adjacent cells with index `i + 1`.
- Restore the saved character before returning the result.

The grid doubles as the visited structure. Because the alphabet is restricted to English letters, `#` cannot match any character from the target.

The outer loops try every cell matching the first letter. It is possible for the first matching cell to fail while a later one succeeds.

## Walkthrough: searching for SEE

Use zero-based coordinates. The implementations visit neighbors in this order: down, up, right, left.

![Animated DFS flowchart showing the SEE search, including rejected neighbors, temporary marks, success and restored grid.](assets/lc79-word-search-flow.gif)

*The search marks only the current path. A failed branch does not make a cell permanently unavailable.*

| Step | Candidate or action | Active path | Result |
|---|---|---|---|
| 1 | Match S at (1,0), mark it | S | Continue |
| 2 | Try (2,0), (0,0), (1,1), (1,-1) | S | A, A, F and out of bounds all fail |
| 3 | Restore (1,0) | Empty | First start fails |
| 4 | Match S at (1,3), mark it | S | Continue |
| 5 | Move down to E at (2,3), mark it | SE | Need one more E |
| 6 | Try (3,3), (1,3), (2,4) | SE | Out of bounds, marked S, out of bounds |
| 7 | Move left to E at (2,2), mark it | SEE | Full word matched |
| 8 | Call dfs(3,2,3) | SEE | Base case returns true |
| 9 | Restore (2,2), then (2,3), then (1,3) | Empty | Return true |

At step 6, the upward neighbor is the S we already used. Its temporary value is `#`, so the character comparison rejects it. The remaining neighbor on the left is the second E.

Notice that the final recursive call is outside the board. Why is this still successful?

In this implementation, `i` represents the next unconsumed index. Once it equals the word length, no additional cell is required. The base case must run before the coordinate check. Moving that check below the bounds check would break the intended terminal contract.

The successful path is (1,3), (2,3), (2,2). All three original characters are restored as the recursive calls return.

## Kotlin implementation

The following is the repository implementation.

```kotlin
class Solution {
    fun exist(board: Array<CharArray>, word: String): Boolean {
        val rows = board.size
        val cols = board[0].size

        fun dfs(r: Int, c: Int, i: Int): Boolean {
            if (i == word.length) return true
            if (r < 0 || r >= rows || c < 0 || c >= cols || board[r][c] != word[i]) {
                return false
            }
            val saved = board[r][c]
            board[r][c] = '#'
            val found = dfs(r + 1, c, i + 1) || dfs(r - 1, c, i + 1) ||
                dfs(r, c + 1, i + 1) || dfs(r, c - 1, i + 1)
            board[r][c] = saved
            return found
        }

        for (r in 0 until rows) {
            for (c in 0 until cols) {
                if (board[r][c] == word[0] && dfs(r, c, 0)) return true
            }
        }
        return false
    }
}
```

Kotlin's `||` operator short-circuits, so the remaining neighbor calls are skipped after one returns true. The result is stored in `found` rather than returned immediately. This allows the restoration statement to execute on both successful and failed searches.

The bounds checks precede `board[r][c]`, so invalid coordinates cannot cause an array access. A `CharArray` supports direct character replacement without creating a new row.

## Python implementation

The same search works with a list of mutable rows. The type import is included for standalone execution outside LeetCode.

```python
from typing import List

class Solution:
    def exist(self, board: List[List[str]], word: str) -> bool:
        rows = len(board)
        cols = len(board[0])

        def dfs(r: int, c: int, i: int) -> bool:
            if i == len(word):
                return True
            if r < 0 or r >= rows or c < 0 or c >= cols or board[r][c] != word[i]:
                return False
            saved = board[r][c]
            board[r][c] = "#"
            found = (dfs(r + 1, c, i + 1) or dfs(r - 1, c, i + 1) or
                     dfs(r, c + 1, i + 1) or dfs(r, c - 1, i + 1))
            board[r][c] = saved
            return found

        for r in range(rows):
            for c in range(cols):
                if board[r][c] == word[0] and dfs(r, c, 0):
                    return True
        return False
```

Python's `or` also short-circuits. The nested function closes over the board and word. Neither implementation constructs a new string for every path; both advance an integer index instead.

Keep each row as a mutable list of single-character strings in Python. A list of immutable strings would not support the assignment used here.

## Why backtracking is correct

The invariant at entry to `dfs(r, c, i)` is that the active path contains exactly `i` distinct cells spelling the first `i` characters of the word. Those cells are marked with `#`. The next candidate, if there is one, is adjacent to the previous cell (or any starting cell when `i = 0`).

Initially the path is empty, so the invariant holds. For an invalid candidate the function returns false without changing the grid. A valid candidate matches the next letter and cannot be one of the marked cells. Marking it extends the path by one distinct adjacent cell, preserving the invariant for each recursive call.

If `i == word.length`, the invariant gives a complete valid spelling. This proves that a true return cannot describe an invalid path.

Conversely, take any valid spelling path. The outer loops eventually try its first cell unless an earlier search has already succeeded. At each subsequent step the correct neighbor is among the four choices, has the required character, and has not been used on this path. Earlier failed branches restore their marks. Therefore the search can follow every valid path until the base case, proving completeness.

Every matched recursive step increases `i`, and an invalid candidate returns immediately. The search terminates no later than the word length in accepted cells (plus one terminal or rejected call). Restoration preserves the caller's state, including on a successful short-circuit.

## Time and space complexity

Let `m` be the number of rows, `n` the number of columns and `L` the word length.

The outer loops examine at most `m * n` cells. For a matching start, the first cell has at most four neighbors; after that, the previous cell is marked, so at most three neighbors can extend a simple path. Some remaining calls still test invalid coordinates, wrong letters or marked cells, but the work per expanded node is constant.

For L >= 2, the number of possible full paths from one start is bounded by 4 * 3^(L-2), and summing over shorter prefixes and counting their rejected calls keeps the same exponential order. A convenient upper bound that also handles L = 1 is O(m * n * 3^L). It is not a tight runtime prediction for every board: mismatches and boundaries often cut the search much earlier.

A path cannot contain more than m * n distinct cells. The maximum recursion depth is at most min(L, m * n) + 1, so auxiliary space is O(min(L, m * n)), conventionally stated as O(L). The grid is modified and restored in place; there is no separate O(m * n) visited matrix. The Boolean output occupies O(1) space.

For comparison:

| Approach | Worst-case upper bound | Auxiliary space |
|---|---|---|
| Enumerate simple paths, compare a length-L string at the leaves | O(m * n * L * 3^L) | O(L) with one mutable path and in-place marks |
| DFS with prefix checking and a separate visited matrix | O(m * n * 3^L) | O(m * n + L) |
| DFS with prefix checking and in-place marks | O(m * n * 3^L) | O(L) |

The first row assumes you maintain a mutable path and do an O(L) comparison at each leaf. Copying partial strings or keeping all paths adds more work and storage.

## Edge cases that matter

| Board / word | Expected | Why |
|---|---|---|
| [[A]] / A | true | The next call hits the completion condition even if it is out of bounds. |
| [[A]] / AA | false | A cell cannot be reused. |
| [[A,B]] / BA | true | Starting cells are not restricted to the top left. |
| [[A,X],[X,B]] / AB | false | Diagonal moves are not allowed. |
| [[a]] / A | false | Matching is case sensitive. |
| Official example board / ABCB | false | The path would need to reuse a B or find another adjacent B. |
| Official example board / ABCCED | true | Several successive moves form a valid path. |

Also verify that the board equals its original contents after both true and false results. Returning directly from the first successful neighbor before restoration is a common mistake. It leaves temporary marks behind, which can affect subsequent calls using the same board.

## Useful pruning for larger grids

There are inexpensive checks worth considering before the recursive search:

- If L exceeds m * n, return false.
- Count occurrences of each required letter. If the board contains fewer copies than the word requires, return false before exploring.
- If the last letter is rarer than the first, search for the reversed word. Every valid path is reversible because adjacency is symmetric, and this can reduce the number of starting positions.

These are optional extensions, not behavior added to the repository implementations. Frequency counting costs O(m * n + L) time and O(1) additional space under the fixed alphabet; explicitly reversing the word costs O(L) time and space. They do not remove the exponential worst-case bound.

For the stated limits, I prefer the in-place DFS because the mutation is local and reversible. If the caller requires an immutable board or concurrent readers need to see it unchanged during the search, use a separate visited matrix instead.

## References

- [LeetCode 79: Word Search](https://leetcode.com/problems/word-search/) (Medium, Top Interview 150)
- [Kotlin solution](https://github.com/synchz/leetcode/blob/main/kotlin/0079-word-search.kt)
- [Python solution](https://github.com/synchz/leetcode/blob/main/python/0079-word-search.py)
