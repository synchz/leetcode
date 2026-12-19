---
title: "LeetCode 6: Zigzag Conversion"
cover: cover.png
source: article.md
---

*Medium · Top Interview 150 · String simulation*

The easiest way to get this problem wrong is to spend time building a rectangular matrix. The output does not need the empty cells in that matrix. It only needs the characters grouped by the row in which they appear.

That changes the implementation. Keep one buffer per row, walk down and then up through the row indexes, and concatenate the buffers when the input has been consumed.

- **Problem:** [LeetCode 6, Zigzag Conversion](https://leetcode.com/problems/zigzag-conversion/)
- **Kotlin:** [0006-zigzag-conversion.kt](https://github.com/synchz/leetcode/blob/main/kotlin/0006-zigzag-conversion.kt)
- **Python:** [0006-zigzag-conversion.py](https://github.com/synchz/leetcode/blob/main/python/0006-zigzag-conversion.py)
- **Repository:** [synchz/leetcode](https://github.com/synchz/leetcode)

## 1. Understand the transformation

Given a string `s` and a row count `numRows`, write the characters in a zigzag pattern. Start at the top row, move down one row for each character, and reverse direction after reaching the bottom. Continue moving upward until the top row is reached, then repeat.

The required output is the contents of each row concatenated from the first row to the last.

For the first example:

```text
Input:  s = "PAYPALISHIRING", numRows = 3
Output: "PAHNAPLSIIGYIR"
```

The conceptual arrangement is:

```text
P   A   H   N
A P L S I I G
Y   I   R
```

The important constraints are `1 <= s.length <= 1000` and `1 <= numRows <= 1000`. The input contains English letters, commas, and periods. The number of rows can be greater than or equal to the number of characters, so the implementation needs a direct return for that case. [Official problem statement](https://leetcode.com/problems/zigzag-conversion/).

## 2. Start with the representation

A literal simulation could allocate a two-dimensional grid, place each character at a row and column, then scan the grid row by row.

That representation stores information the answer never uses. Empty cells do not affect the order of the characters. The column coordinate is also unnecessary because characters are appended in their original input order within each row.

The only state that matters is:

| State | Meaning |
|---|---|
| `rows[r]` | Characters assigned to row `r`, in input order |
| `row` | Row that receives the next character |
| `step` | Direction of the next row movement: `1` downward or `-1` upward |

This is a streaming simulation. Each input character is assigned once, and the buffers preserve the order needed for the final concatenation.

## 3. Derive the boundary transition

The row index follows a repeating sequence. With three rows, it is:

```text
0, 1, 2, 1, 0, 1, 2, 1, ...
```

With four rows, it is:

```text
0, 1, 2, 3, 2, 1, 0, 1, ...
```

The transition has two rules:

1. At row `0`, the next movement must be downward, so set `step = 1`.
2. At row `numRows - 1`, the next movement must be upward, so set `step = -1`.

After correcting the direction at the current boundary, update the row with `row += step`.

The order matters. Append the current character first, inspect the boundary of the row that received it, update the direction, and only then move to the next row. This makes both endpoints part of the output exactly once.

The starting state is `row = 0` and `step = 1`. The first character goes into row zero. The boundary check keeps the movement downward, so the next character goes into row one.

## 4. Walk through the example

Use `s = "PAYPALISHIRING"` and `numRows = 3`.

The row sequence is `0, 1, 2, 1`, repeated. The table below records the row receiving each character. The direction shown is the direction after the boundary check for that character.

| Input index | Character | Row used | Direction after placement | Row buffers |
|---:|:---:|---:|:---:|---|
| 0 | P | 0 | down | `P / "" / ""` |
| 1 | A | 1 | down | `P / A / ""` |
| 2 | Y | 2 | up | `P / A / Y` |
| 3 | P | 1 | up | `P / AP / Y` |
| 4 | A | 0 | down | `PA / AP / Y` |
| 5 | L | 1 | down | `PA / APL / Y` |
| 6 | I | 2 | up | `PA / APL / YI` |
| 7 | S | 1 | up | `PA / APLS / YI` |
| 8 | H | 0 | down | `PAH / APLS / YI` |
| 9 | I | 1 | down | `PAH / APLSI / YI` |
| 10 | R | 2 | up | `PAH / APLSI / YIR` |
| 11 | I | 1 | up | `PAH / APLSII / YIR` |
| 12 | N | 0 | down | `PAHN / APLSII / YIR` |
| 13 | G | 1 | down | `PAHN / APLSIIG / YIR` |

At the end of the scan, the buffers are:

```text
row 0: PAHN
row 1: APLSIIG
row 2: YIR
```

Joining them in row order gives:

```text
PAHN + APLSIIG + YIR = PAHNAPLSIIGYIR
```

The animated flow diagram in `assets/zigzag-flow.gif` shows the same input as the characters are assigned. `assets/zigzag-flow.png` is the static fallback with the conceptual layout, final buffers, and output.

## 5. Kotlin implementation

The following is the repository implementation.

```kotlin
class Solution {
    fun convert(s: String, numRows: Int): String {
        if (numRows == 1 || numRows >= s.length) return s
        val rows = Array(numRows) { StringBuilder() }
        var row = 0
        var step = 1
        for (ch in s) {
            rows[row].append(ch)
            if (row == 0) step = 1
            else if (row == numRows - 1) step = -1
            row += step
        }
        return rows.joinToString("") { it.toString() }
    }
}
```

`Array(numRows) { StringBuilder() }` creates a distinct mutable buffer for every row. This is important: each row must retain its own sequence, and appending to one row must not affect another.

`StringBuilder.append` adds a character without creating a new immutable string for every append. The loop then changes only the row and direction state. Finally, `joinToString` visits the row buffers in array order and creates the returned string.

The early return handles both cases in which the zigzag cannot change the input:

- With one row, every character belongs to row zero.
- When `numRows >= s.length`, the input cannot reach a second row, so the original order is already the answer.

## 6. Python implementation

The following is the repository implementation.

```python
class Solution:
    def convert(self, s: str, numRows: int) -> str:
        if numRows == 1 or numRows >= len(s):
            return s
        rows = [""] * numRows
        row = 0
        step = 1
        for ch in s:
            rows[row] += ch
            if row == 0:
                step = 1
            elif row == numRows - 1:
                step = -1
            row += step
        return "".join(rows)
```

The control flow is the same as Kotlin. Python's `rows = [""] * numRows` is safe here because strings are immutable. Each `rows[row] += ch` assigns a new string back to one list slot; it does not mutate a shared string object.

There is one language-specific complexity detail worth keeping visible. Python strings are immutable, so concatenating a character to an existing row string may copy the existing row contents. The language does not promise constant-time `+=` for strings. In a strict worst-case analysis, repeated row-string concatenation can therefore take **O(n²)** time, even though the row assignment logic itself performs one iteration per input character. The final `join` is linear.

If a guaranteed linear-time Python implementation is required, store characters in per-row lists and join each list once. That changes the supplied implementation, so the code above remains unchanged here to match the repository.

## 7. Correctness argument

Consider the invariant immediately before each loop iteration:

- `row` is the row where the next input character belongs in the zigzag traversal.
- Each row buffer contains exactly the characters already processed that belong to that row, in their original input order.
- `step` points toward the next row after the current position, except that a boundary check is applied after appending the current character.

Initially, no characters have been processed. The next character belongs in row zero, `row` is zero, and the initial direction is downward. The invariant holds.

For the next character, the algorithm appends it to `rows[row]`. This places it in the row selected by the traversal and preserves input order because characters are processed from left to right.

If the current row is the first row, the next move must be downward. If it is the last row, the next move must be upward. Otherwise, the direction remains unchanged. Updating `row` by `step` therefore selects the correct row for the next character. The invariant is preserved.

When the loop ends, every input character has been assigned to exactly one row, and every row buffer preserves the order of its assigned characters. Reading the conceptual zigzag line by line is exactly the same as concatenating those buffers in row order. The returned string is therefore the required conversion.

The loop terminates because each iteration consumes exactly one character and the input is finite.

## 8. Complexity analysis

Let `n` be the length of `s` and `r` be `numRows`.

| Operation or resource | Kotlin | Supplied Python |
|---|---:|---:|
| Early-return check | O(1) | O(1) |
| Character traversal | O(n) | O(n) loop iterations |
| Appending to row buffers | O(n) total amortized with `StringBuilder` | Up to O(n²) total worst case due to immutable string concatenation |
| Final row concatenation | O(n) | O(n) |
| Auxiliary row storage | O(n + r) | O(n + r) |
| Returned output | O(n) | O(n) |

For Kotlin, the total time is **O(n)** and auxiliary space is **O(n + r)**. Since the constraints allow `r` to be as large as `n`, this is O(n). The row array itself uses O(r) references, while the buffers collectively hold at most n characters.

For the exact Python code shown, the strict worst-case time bound is **O(n²)** because `rows[row] += ch` can repeatedly copy an increasingly long immutable string. Its auxiliary storage remains O(n + r), excluding the returned output. If per-row character lists are used instead, appending is amortized O(1), and the complete algorithm becomes O(n) time with O(n + r) auxiliary space.

This distinction is useful in interviews. The row traversal is linear in both languages, but the cost of the chosen buffer operation depends on the language and data structure.

## 9. Edge cases

| Input | Expected output | Why |
|---|---|---|
| `s = "A", numRows = 1` | `"A"` | One row needs no movement |
| `s = "AB", numRows = 3` | `"AB"` | There are fewer characters than rows |
| `s = "ABC", numRows = 2` | `"ACB"` | Direction reverses at each endpoint |
| `s = "PAYPALISHIRING", numRows = 4` | `"PINALSIGYAHRPI"` | The traversal includes diagonal upward steps |
| `s = "AB", numRows = 1` | `"AB"` | All characters remain in row zero |

The official constraints exclude an empty string and a zero row count. The early-return condition is still safe for an empty string in these implementations, but callers must not pass `numRows = 0` with a nonempty string.

## 10. Common mistakes

**Building a full matrix.** A matrix makes the drawing look familiar, but most cells are empty. Per-row buffers keep only the data needed for the answer.

**Changing direction before appending.** The current character belongs to the current row. Reverse direction after placing it at a boundary, then calculate the next row.

**Reversing at the wrong index.** The bottom row is `numRows - 1`, not `numRows`. Array indexes are zero-based.

**Forgetting the one-row case.** With one row, the top and bottom boundaries are the same. A normal direction update would not represent a meaningful traversal. Return the input directly.

**Assuming every append has the same cost in every language.** Kotlin's `StringBuilder` is designed for mutable accumulation. Python strings are immutable, so repeated `+=` has a different worst-case cost.

## 11. A useful follow-up: derive the cycle length

The row traversal has a period of:

\[
cycle = 2 \times (numRows - 1)
\]

For three rows, the cycle length is four: `0, 1, 2, 1`. For four rows, it is six: `0, 1, 2, 3, 2, 1`.

This gives another solution: visit each row and calculate which input indexes belong to it. The first and last rows receive one character per cycle. Middle rows receive two characters per cycle, one on the downward segment and one on the upward diagonal.

That approach can also run in O(n) time, but it requires index arithmetic and careful handling of the diagonal position. The simulation used here is easier to inspect because its state directly mirrors the movement described in the problem.

I prefer the row simulation when the goal is a clear implementation. The cycle-based version is useful when an interviewer asks for a formula-driven traversal or when the row-to-index relationship itself is the focus.

## 12. Interview takeaway

The main decision is the representation. A drawn zigzag suggests a two-dimensional grid, but the output only needs characters grouped by row. Once that is clear, the traversal needs only a row index and a direction flag.

When solving a simulation problem, ask which parts of the visual model affect the final output. Removing coordinates or empty cells that do not contribute to the answer often produces a smaller and easier-to-reason-about implementation.

## Sources

- [LeetCode 6, Zigzag Conversion](https://leetcode.com/problems/zigzag-conversion/)
- [Kotlin solution in synchz/leetcode](https://github.com/synchz/leetcode/blob/main/kotlin/0006-zigzag-conversion.kt)
- [Python solution in synchz/leetcode](https://github.com/synchz/leetcode/blob/main/python/0006-zigzag-conversion.py)
