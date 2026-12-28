---
title: "LeetCode 22: Generate Parentheses with Backtracking"
cover: lc22-cover.png
source: article.md
---

When building a string of parentheses, the most useful check happens before adding the next character. If the prefix already contains more closing parentheses than opening ones, nothing we append can make that prefix valid.

LeetCode 22 is a good example of how to move validation into the search itself.

## What are we generating?

Given an integer `n`, return every distinct balanced string containing exactly `n` pairs of parentheses. Each string has length `2n`. Every opening parenthesis must have a matching closing parenthesis that appears later.

For `n = 3`, the five valid strings are:

```text
((()))
(()())
(())()
()(())
()()()
```

For `n = 1`, the only answer is `["()"]`. The official constraint is `1 <= n <= 8`, and the problem is rated Medium.

## Why generating every string wastes work

A straightforward solution makes two choices at each of the `2n` positions, then validates the resulting string. Validation can use a running balance: increment it for an opening parenthesis and decrement it for a closing parenthesis. Reject a string if the balance becomes negative or finishes above zero.

For three pairs, this creates 64 candidates to find five answers. At eight pairs, it creates 65,536 candidates to find 1,430 answers. These are candidate counts, not execution benchmarks.

The problem with waiting until the end is that many prefixes are already impossible. A string beginning with a closing parenthesis cannot become valid regardless of its remaining characters. A prefix containing more than `n` opening parentheses cannot be part of an answer either.

We can check both conditions before making the recursive call.

## Two counters are enough

Maintain a mutable path of characters and two counters:

- `open` counts the opening parentheses already placed.
- `close` counts the closing parentheses already placed.

Every recursive call maintains `0 <= close <= open <= n`. The path has length `open + close`.

There are two independent decisions:

| Candidate | Condition | Reason |
|---|---|---|
| Append `(` | `open < n` | There is an unused opening parenthesis. |
| Append `)` | `close < open` | There is an unmatched opening parenthesis to close. |

When the path reaches length `2n`, save a string snapshot of it. Otherwise, try the opening branch first, then the closing branch when allowed.

Each branch appends a character, calls the search recursively and removes that character when the call returns. Removing it restores the path so the next branch starts from the correct prefix.

These conditions need separate `if` statements. At a prefix such as `(`, both decisions are valid. Choosing only one would lose some answers.

## Walk through n = 3

Start with an empty path and both counters at zero. The root can only append an opening parenthesis. The algorithm always tries opening before closing, so the first complete path is `((()))`.

| Path | open | close | Decision |
|---|---:|---:|---|
| Empty | 0 | 0 | Only opening is allowed. |
| `(` | 1 | 0 | Both are allowed. Explore opening first. |
| `((` | 2 | 0 | Both are allowed. Explore opening first. |
| `(((` | 3 | 0 | Opening limit reached. Append closing. |
| `((()` | 3 | 1 | Append closing. |
| `((())` | 3 | 2 | Append closing. |
| `((()))` | 3 | 3 | Save the string and return. |

![Animated recursive flowchart showing the two branching conditions, the current path and the five generated strings for n = 3.](assets/lc22-backtracking-flow.gif)

*The search tries opening first, restores the path after every recursive call and records each complete string once.*

After saving the first result, the calls unwind. The path eventually returns to `((`, with two opening parentheses and zero closing parentheses.

What can the search do next at `((`? The opening branch has already finished, but the closing branch has not. Since `0 < 2`, the next character is `)`, producing `(()`.

From there, opening is allowed again. The first result from this branch is `(()())`. After that branch returns, closing at `(()` produces `(())`, which must open again because the counts are equal.

At the end of the traversal, the result list contains, in this exact order, `((()))`, `(()())`, `(())()`, `()(())` and `()()()`.

## Kotlin implementation

The Kotlin version uses a single `StringBuilder` shared by the recursive calls.

```kotlin
class Solution {
    fun generateParenthesis(n: Int): List<String> {
        val result = mutableListOf<String>()
        val sb = StringBuilder()

        fun backtrack(open: Int, close: Int) {
            if (sb.length == 2 * n) {
                result.add(sb.toString())
                return
            }
            if (open < n) {
                sb.append('(')
                backtrack(open + 1, close)
                sb.deleteCharAt(sb.length - 1)
            }
            if (close < open) {
                sb.append(')')
                backtrack(open, close + 1)
                sb.deleteCharAt(sb.length - 1)
            }
        }

        backtrack(0, 0)
        return result
    }
}
```

The parameters belong to individual calls, but `sb` is shared. We therefore need to restore the builder after each recursive branch. Deleting its last character is sufficient because the deeper call has already restored everything it appended.

At the base case, `sb.toString()` creates an immutable snapshot. Storing the mutable builder itself would not preserve the contents of each result.

## Python implementation

Python follows the same operation order with a list of individual characters.

```python
from typing import List

class Solution:
    def generateParenthesis(self, n: int) -> List[str]:
        result = []
        path = []

        def backtrack(open_count: int, close_count: int) -> None:
            if len(path) == 2 * n:
                result.append("".join(path))
                return
            if open_count < n:
                path.append("(")
                backtrack(open_count + 1, close_count)
                path.pop()
            if close_count < open_count:
                path.append(")")
                backtrack(open_count, close_count + 1)
                path.pop()

        backtrack(0, 0)
        return result
```

Appending and popping at the end of a list avoids rebuilding a full string at every recursive step. Joining the characters produces a separate string only when a complete answer is ready.

The explicit `List` import makes this snippet usable outside the LeetCode environment. The search logic matches the repository implementation.

## Why this returns exactly the valid strings

The invariant holds at the root because both counts are zero.

Suppose it holds for the current path. The opening branch increments `open` only when it is below `n`, so the upper bound remains valid. The closing branch increments `close` only when it is below `open`, so the balance never becomes negative. Neither operation changes the relative order of existing characters.

A path of length `2n` satisfies `open + close = 2n`. Since neither count exceeds `n`, both must equal `n`. Combined with the prefix invariant, this proves every saved string is balanced.

For completeness, take any valid string and follow its characters from left to right. Each opening character satisfies the opening condition, and each closing character satisfies the closing condition before it is appended. The algorithm explores both allowed branches, so it reaches that string.

No two paths through the search produce the same string because each branch fixes a different character at a particular position. The recursion terminates because every descent increases the path length by one, up to `2n`.

## Time and space complexity

Let `n` be the number of pairs and `C_n` be the number of valid strings. This is the nth Catalan number:

```text
C_n = (2n choose n) / (n + 1)
C_n = Θ(4^n / n^(3/2))
```

The exhaustive approach visits all `4^n` complete strings. Checking each in O(n) time gives O(n * 4^n) worst-case time. A mutable path and recursion require O(n) auxiliary space, excluding the returned strings.

For backtracking, every visited prefix is extendable to a valid answer: finish adding the remaining opening parentheses, then add the remaining closing parentheses. Every prefix thus lies on at least one root-to-answer path of length `2n`.

There are at most `1 + 2n * C_n` visited nodes, so the traversal with constant-time or amortized constant-time append and removal costs O(n * C_n). At each of the `C_n` leaves, creating a string copies `2n` characters. This gives an output-sensitive time bound of Θ(n * C_n), equivalent to Θ(4^n / sqrt(n)). We cannot avoid the cost of writing that output if the interface requires all strings.

The result storage is Θ(n * C_n), including string contents and list references. Beyond the output, the mutable path and recursion stack each use O(n) space. Maximum call depth is `2n + 1`, including the root.

| Approach | Worst-case time | Auxiliary space | Output space |
|---|---|---|---|
| Enumerate, then validate | O(n * 4^n) | O(n) | Θ(n * C_n) |
| Backtracking with pruning | Θ(n * C_n) | O(n) | Θ(n * C_n) |

## Edge cases and interview follow-up

| Input | Expected result |
|---|---|
| `n = 1` | `["()"]` |
| `n = 2` | `["(())", "()()"]` |
| `n = 3` | Five strings, in the order shown above. |
| `n = 8` | 1,430 distinct balanced strings of length 16. |

A common mistake is allowing closing whenever `close < n`. That only checks the total number of closing parentheses, not whether there is an opening parenthesis available to match. Another is forgetting to remove a character after a recursive call, leaving the next branch with a corrupted prefix.

If the interviewer asks only for the count, generating all strings is unnecessary. A dynamic programming recurrence using Catalan numbers can count the results in O(n²) arithmetic operations and O(n) storage. If the strings are required one at a time, a generator or callback can avoid retaining the whole result list. It cannot avoid the time needed to produce every string.

The useful pattern is to identify constraints that apply to partial solutions. If a prefix cannot be extended into a valid answer, there is no reason to explore the subtree below it.

## References

- [LeetCode 22. Generate Parentheses](https://leetcode.com/problems/generate-parentheses/)
- [Kotlin solution](https://github.com/synchz/leetcode/blob/main/kotlin/0022-generate-parentheses.kt)
- [Python solution](https://github.com/synchz/leetcode/blob/main/python/0022-generate-parentheses.py)
