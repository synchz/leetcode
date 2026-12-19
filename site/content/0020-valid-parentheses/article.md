---
title: "LeetCode 20: Valid Parentheses — Why nesting needs a stack"
cover: cover.png
source: article.md
---

By Prikshit Chaudhary | Easy | Top Interview 150 | Stack

![Matching nested brackets using a last-in, first-out stack](assets/cover.png)

`([)]` contains one opening and one closing bracket of each type. Yet it is invalid. Counting brackets tells us whether the totals match, but it cannot tell us whether they close in the correct order.

## The problem

Given a string `s` containing only `(`, `)`, `[`, `]`, `{`, and `}`, determine whether every opening bracket has a closing bracket of the same type, in the correct nesting order. A closing bracket must never appear without a corresponding unmatched opening bracket.

The input length is between 1 and 10,000 characters. Return a Boolean, not the corrected string or the number of matching pairs.

| Input | Output | Reason |
|---|---|---|
| `()` | `true` | One matching pair |
| `()[]{}` | `true` | Independent pairs |
| `([{}])` | `true` | Correct nesting |
| `([)]` | `false` | Crossing pairs |
| `(]` | `false` | Different types |

## Deriving the solution

One straightforward approach repeatedly removes adjacent matching pairs: `()`, `[]`, and `{}`. A valid nonempty string always contains an innermost pair with no brackets between its endpoints. Remove such pairs until the string is empty or no more removals are possible. Removing an adjacent matching pair preserves validity in both directions: it is a complete nested unit that can be inserted or removed without changing the matching of surrounding brackets.

For `([{}])`, the intermediate strings are `([])`, `()`, and the empty string. For `([)]`, no adjacent matching pair exists.

The problem is repeated scanning and copying. With deeply nested input, a pass may remove only one pair. Repeated immutable string replacement takes quadratic time in the worst case and linear peak auxiliary space if old strings are discarded.

Instead of searching for innermost pairs repeatedly, process the input once. At any closing bracket, the only opening bracket that can legally match it is the most recent unmatched opening bracket. This is a last-in, first-out (LIFO) relationship, which is exactly what a stack provides.

## The stack invariant

The stack stores unmatched opening brackets in their original encounter order. Its last element is the only candidate for the next closing bracket.

For each character `c`:

1. If it opens a pair, push it onto `stack`.
2. Otherwise, reject immediately if the stack is empty.
3. Pop the top opening bracket and compare its type with `c`. Reject a mismatch.
4. After processing all characters, accept only if the stack is empty.

A queue would match the oldest opening bracket first, which is incorrect for nested input such as `([])`.

## Walkthrough: `([{}])`

![Animated flowchart showing each character, branch decision, and stack update for ([{}])](assets/flow.gif)

The stack is written from bottom to top, with the top at the right.

| Index | c | Stack before | Operation | Stack after |
|---:|---|---|---|---|
| 0 | `(` | empty | Push | `(` |
| 1 | `[` | `(` | Push | `([` |
| 2 | `{` | `([` | Push | `([{` |
| 3 | `}` | `([{` | Pop `{`, match | `([` |
| 4 | `]` | `([` | Pop `[`, match | `(` |
| 5 | `)` | `(` | Pop `(`, match | empty |

After index 2, which closing bracket can appear next? Only `}`. A `]` would attempt to close the outer square bracket while the inner curly bracket is still open. Even if a later `}` appeared, the nesting would already be invalid.

At the end, all six characters have been consumed and the stack is empty, so the result is `true`.

## Kotlin implementation

```kotlin
class Solution {
    fun isValid(s: String): Boolean {
        val stack = ArrayDeque<Char>()
        for (c in s) {
            when (c) {
                '(', '[', '{' -> stack.addLast(c)
                else -> {
                    if (stack.isEmpty()) return false
                    val top = stack.removeLast()
                    if ((c == ')' && top != '(') || (c == ']' && top != '[') || (c == '}' && top != '{')) return false
                }
            }
        }
        return stack.isEmpty()
    }
}
```

`ArrayDeque` provides efficient operations at either end. Here, `addLast` and `removeLast` operate on the same end, making it a stack. The empty check must precede `removeLast`, which would otherwise throw. The `else` branch is safe because the problem guarantees that every non-opening character is a closing bracket. For arbitrary text, explicitly validate or define how to handle other characters.

## Python implementation

```python
class Solution:
    def isValid(self, s: str) -> bool:
        pairs = {")": "(", "]": "[", "}": "{"}
        stack = []
        for c in s:
            if c in pairs:
                if not stack or stack.pop() != pairs[c]:
                    return False
            else:
                stack.append(c)
        return not stack
```

The dictionary maps each closing bracket to the opening bracket it requires. Python evaluates `or` from left to right and short-circuits: when `not stack` is true, `stack.pop()` is not evaluated. Otherwise, the last element is removed and compared. The final `not stack` converts emptiness to a Boolean. As in Kotlin, the restricted alphabet is essential to the classification of characters.

## Why the algorithm is correct

Use induction on the number of processed characters. Before each iteration, provided the algorithm has not rejected, the stack contains exactly the unmatched opening brackets of the processed prefix in encounter order, and all completed pairs in that prefix are properly nested.

Initially the prefix and stack are empty, so the invariant holds. An opening bracket adds a new unmatched bracket at the end, preserving the invariant. A closing bracket with an empty stack cannot be matched by any earlier opening bracket. If the stack is nonempty but its top has the wrong type, matching an older bracket would cross the still-open inner pair. Neither error can be repaired by a later character. If the top matches, popping it completes the innermost pair and preserves the invariant.

The loop terminates because each iteration consumes one character or returns immediately. When the loop finishes, an empty stack means every opening bracket has been matched and all pairs are properly nested. A nonempty stack means some opening brackets remain unmatched. Therefore the algorithm returns true exactly for valid strings.

## Complexity

Let `n` be the string length and `d` the maximum number of simultaneously unmatched opening brackets encountered before termination.

| Approach | Worst-case time | Peak auxiliary space |
|---|---|---|
| Repeated immutable string reduction | O(n²) | O(n) |
| Stack | O(n) | O(d), at most O(n) |

Each character is visited once. Each opening bracket is pushed at most once and popped at most once. Dynamic array growth can make an individual push linear in the current stack size, but pushes are amortized constant time. End pops are constant time amortized. The Python dictionary has exactly three entries, so lookup is bounded constant time here, even though general hash tables have different worst-case behavior. The Kotlin comparisons also take constant time.

A mismatch at the first character can terminate in constant time. Deep nesting requires linear stack storage in the worst case. The Boolean output requires constant space, separately from the stack.

## Edge cases and interview follow-ups

| Input | Expected | What it tests |
|---|---|---|
| `(` | false | Unclosed opening bracket |
| `)` | false | Empty stack on closing |
| `)(` | false | Order, despite balanced totals |
| `([)]` | false | Wrong top type |
| `(()` | false | Leftover stack |
| `()[]{}` | true | Repeated empty stack transitions |
| 5,000 opening `(` followed by 5,000 closing `)` | true | Maximum valid depth under the length limit |
| 10,000 opening `(` | false | Maximum stack growth |

A common mistake is returning true as soon as the stack becomes empty. That only validates the prefix: `())` still fails on the final character.

For a single bracket type, a counter is sufficient: increment for an opening bracket, decrement for a closing bracket, reject a negative count and require zero at the end. That reduces auxiliary space to O(1). With multiple types, the order of unmatched brackets matters, so a single count cannot replace the stack.

The same pattern appears in delimiter validation and parsing nested structures. A real parser needs additional rules for tokens, strings, escapes, and comments; this solution deliberately handles only the six bracket characters.

## References

- [Original LeetCode problem](https://leetcode.com/problems/valid-parentheses/)
- [Solution repository](https://github.com/synchz/leetcode) — Kotlin: `kotlin/0020-valid-parentheses.kt`; Python: `python/0020-valid-parentheses.py`.
