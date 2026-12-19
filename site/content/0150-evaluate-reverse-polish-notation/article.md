---
title: "LeetCode 150: Evaluate Reverse Polish Notation"
source: article.md
---

**Medium · Top Interview 150 · Stack**

A stack is enough to evaluate a complete arithmetic expression when the operators already appear after their operands. The important detail is operand order: the first value popped is the right operand, and the second value popped is the left operand.

![Cover: Evaluate Reverse Polish Notation](assets/cover.png)

## Problem statement

Given a list of tokens representing a valid expression in Reverse Polish Notation (RPN), evaluate the expression and return its integer value.

In ordinary infix notation, an expression such as `(2 + 1) * 3` places each operator between its operands. RPN writes the same expression as:

```text
2 1 + 3 *
```

The operator appears after the values it combines. That order removes the need to parse parentheses or apply multiplication precedence.

**Example**

```text
Input:  ["2", "1", "+", "3", "*"]
Output: 9
```

The `+` consumes `2` and `1`, producing `3`. The next operator, `*`, consumes that result and the remaining `3`.

The official problem guarantees a valid expression, no division by zero, and that the answer and every intermediate result fit in a signed 32-bit integer. The token array contains between 1 and 10,000 entries, and numeric tokens are in the range `[-200, 200]`.

Problem: [LeetCode 150: Evaluate Reverse Polish Notation](https://leetcode.com/problems/evaluate-reverse-polish-notation/)

## Why a stack matches the expression

Read the tokens from left to right. A number cannot be evaluated yet, because the operator that uses it may appear later. Keep that number on a stack.

When an operator arrives, its two operands are the two most recently produced values that have not already been consumed. A stack exposes those values in exactly that order.

For an operator `op`:

1. Pop `b`, the right operand.
2. Pop `a`, the left operand.
3. Compute `a op b`.
4. Push the result.

The order matters for subtraction and division. For example, the tokens `["8", "2", "-"]` mean `8 - 2`, not `2 - 8`. The top of the stack is `2`, so it must be stored as `b`.

### The invariant

After processing any prefix of the token array, the stack contains the values of all completed subexpressions in that prefix that have not yet been consumed by a later operator. The values remain in the order required by the remaining expression.

A number adds one pending value. An operator replaces the two pending values at the top with their combined value. Therefore, each token preserves the invariant.

Because the input is a valid RPN expression, consuming the final token leaves exactly one value on the stack. That value is the expression result.

## Walk through the expression

Use the third official example:

```text
tokens = [
  "10", "6", "9", "3", "+", "-11",
  "*", "/", "*", "17", "+", "5", "+"
]
```

The table shows the stack after each token. The rightmost value is the top.

| Token | Operation | Stack after processing |
|---|---|---|
| `10` | Push 10 | `[10]` |
| `6` | Push 6 | `[10, 6]` |
| `9` | Push 9 | `[10, 6, 9]` |
| `3` | Push 3 | `[10, 6, 9, 3]` |
| `+` | `9 + 3 = 12` | `[10, 6, 12]` |
| `-11` | Push -11 | `[10, 6, 12, -11]` |
| `*` | `12 * -11 = -132` | `[10, 6, -132]` |
| `/` | `6 / -132 = 0` | `[10, 0]` |
| `*` | `10 * 0 = 0` | `[0]` |
| `17` | Push 17 | `[0, 17]` |
| `+` | `0 + 17 = 17` | `[17]` |
| `5` | Push 5 | `[17, 5]` |
| `+` | `17 + 5 = 22` | `[22]` |

Notice the division step. The exact quotient is a fraction between `-1` and `0`. The problem requires truncation toward zero, so the integer result is `0`. Rounding down would produce `-1`, which is incorrect.

![Animated flow: stack state after each token](assets/rpn-evaluation-flow.gif)

The animation follows the same token order and stack states as the table. If a platform does not play the GIF, use the static storyboard:

![Static fallback: RPN evaluation stack trace](assets/rpn-evaluation-flow-fallback.png)

## Implementation

The implementation follows the invariant directly. There is no separate expression tree and no need to convert the expression to infix notation.

### Kotlin

```kotlin
// 150. Evaluate Reverse Polish Notation
// [https://leetcode.com/problems/evaluate-reverse-polish-notation/](https://leetcode.com/problems/evaluate-reverse-polish-notation/)
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Walk the tokens with a stack of numbers. A number is pushed. An operator pops
//   the right and left operands, applies the operation, and pushes the result.
//   Division truncates toward zero. The last value on the stack is the answer.
//
// Complexity: time O(n), space O(n)

class Solution {
    fun evalRPN(tokens: Array<String>): Int {
        val stack = ArrayDeque<Int>()
        for (t in tokens) {
            when (t) {
                "+", "-", "*", "/" -> {
                    val b = stack.removeLast()
                    val a = stack.removeLast()
                    stack.addLast(
                        when (t) {
                            "+" -> a + b
                            "-" -> a - b
                            "*" -> a * b
                            else -> a / b
                        }
                    )
                }
                else -> stack.addLast(t.toInt())
            }
        }
        return stack.last()
    }
}
```

`ArrayDeque` is used as a stack by adding and removing values at the end. `removeLast()` retrieves the most recent operand. The nested `when` evaluates the operator with `a` on the left and `b` on the right. Kotlin integer division truncates toward zero, matching the problem requirement.

The final `last()` is safe because the statement guarantees a valid expression that evaluates to one result.

### Python

```python
# 150. Evaluate Reverse Polish Notation
# [https://leetcode.com/problems/evaluate-reverse-polish-notation/](https://leetcode.com/problems/evaluate-reverse-polish-notation/)
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Walk the tokens with a stack of numbers. A number is pushed. An operator pops
#   the right and left operands, applies the operation, and pushes the result.
#   Division truncates toward zero. The last value on the stack is the answer.
#
# Complexity: time O(n), space O(n)

class Solution:
    def evalRPN(self, tokens: List[str]) -> int:
        stack = []
        for t in tokens:
            if t in "+-*/" and len(t) == 1:
                b = stack.pop()
                a = stack.pop()
                if t == "+":
                    stack.append(a + b)
                elif t == "-":
                    stack.append(a - b)
                elif t == "*":
                    stack.append(a * b)
                else:
                    stack.append(int(a / b))
            else:
                stack.append(int(t))
        return stack[-1]
```

Python lists support the stack operations needed here. `append()` pushes a value and `pop()` removes the top value. The operator check is explicit, so a negative integer such as `"-11"` is parsed as a number rather than treated as an operator.

Python's `//` operator is not interchangeable with the required division. Floor division rounds toward negative infinity: `-7 // 3` is `-3`. The required result is `-2`, because division must truncate toward zero. The supplied implementation uses `int(a / b)`. The problem bounds every intermediate value to 32 bits, so conversion through Python's floating-point division retains sufficient precision for this input domain.

`List` is supplied by LeetCode's Python execution environment in the standard problem interface.

## Division deserves a separate check

The most common cross-language mistake is assuming that integer division has the same negative-number behavior everywhere.

| Expression | Truncate toward zero | Floor division |
|---|---:|---:|
| `7 / 3` | `2` | `2` |
| `-7 / 3` | `-2` | `-3` |
| `7 / -3` | `-2` | `-3` |
| `-7 / -3` | `2` | `2` |

A positive-only test set will not expose the difference. Keep a negative numerator or denominator in the boundary tests.

## A slower alternative

One possible approach repeatedly scans the token sequence for an operator, evaluates the two preceding values, replaces the three tokens with the result, and starts scanning again. Each replacement shortens the expression, but restarting the scan can revisit most of the remaining tokens.

With `n` tokens, that repeated work can grow to `O(n²)` time. It also requires mutating or rebuilding the token sequence.

The stack processes each token once. Each token causes one push, or two pops and one push. Those operations are constant time, so the full traversal is linear.

## Correctness argument

Consider the stack after processing a prefix of the input.

- If the next token is an integer, it begins a new pending subexpression. Pushing it preserves every existing pending value and adds the new one.
- If the next token is an operator, validity of the RPN expression guarantees that two pending operands are available. The most recently produced operand is the right operand, and the one below it is the left operand. Popping both and pushing their computed value replaces those two completed subexpressions with their parent expression.

In either case, the stack continues to represent the completed subexpressions that are waiting for later operators. This is the invariant.

At the end of a valid RPN expression, every operation has consumed its operands and the complete expression has been reduced to one value. The algorithm returns that value, so it returns the expression's correct evaluation.

## Complexity analysis

Let `n` be the number of tokens.

**Time: `O(n)`**

The algorithm visits each token exactly once. A numeric token is parsed and pushed. An operator performs two stack removals, one arithmetic operation, and one push. Each of these operations is constant time. Since the problem bounds numeric token values, parsing each token does not change the linear bound in the number of tokens.

**Auxiliary space: `O(n)`**

In the worst case, a valid expression can begin with a long sequence of operands before its operators appear. The stack can therefore hold a number of values proportional to `n`. The input token array is not counted as auxiliary space.

The implementation does not allocate a second expression, an AST, or a recursion stack.

## Edge cases worth testing

| Input tokens | Expected | What it checks |
|---|---:|---|
| `["42"]` | `42` | A single-token expression |
| `["2", "1", "+"]` | `3` | A single operator |
| `["8", "2", "-"]` | `6` | Left and right operand order |
| `["8", "2", "/"]` | `4` | Exact division |
| `["7", "3", "/"]` | `2` | Positive truncation |
| `["-7", "3", "/"]` | `-2` | Negative truncation toward zero |
| `["7", "-3", "/"]` | `-2` | Negative divisor |
| `["-7", "-3", "/"]` | `2` | Two negative operands |
| `["4", "13", "5", "/", "+"]` | `6` | Division inside a larger expression |

A particularly useful check is `["6", "-132", "/"]`, which evaluates to `0`. It catches implementations that accidentally floor negative quotients.

## Common mistakes

**Popping operands in the wrong order.** For subtraction and division, `b op a` is not equivalent to `a op b`. Pop the right operand first, then the left operand.

**Using floor division in Python.** `a // b` rounds down for negative non-integral quotients. Use truncation toward zero.

**Treating every token beginning with a symbol as an operator.** Negative numbers begin with `-`. Check membership in the four valid operator strings rather than inspecting only the first character.

**Keeping both operands after computing.** An operator consumes its two inputs. Push only the computed result, or the stack will contain values that should no longer be pending.

**Adding unnecessary parsing machinery.** The input is guaranteed to be valid RPN. A parser, precedence table, parenthesis handler, or expression tree is not needed for this task.

## Interview follow-up: what does the stack contain?

The stack does not simply hold the last two numbers. It holds every completed subexpression whose parent operator has not appeared yet.

That distinction explains why the same algorithm handles deeply nested expressions without recursion. Each operation collapses two pending values into one, and the stack naturally tracks how much of the expression remains unresolved.

If the input were not guaranteed to be valid, the implementation would need explicit checks for stack underflow, invalid tokens, division by zero, and a final stack size other than one. Those checks are outside the stated LeetCode contract, so they are intentionally omitted from the submitted solutions.

## Verified implementations

- [Kotlin solution](https://github.com/synchz/leetcode/blob/main/kotlin/0150-evaluate-reverse-polish-notation.kt)
- [Python solution](https://github.com/synchz/leetcode/blob/main/python/0150-evaluate-reverse-polish-notation.py)
- [Original problem statement](https://leetcode.com/problems/evaluate-reverse-polish-notation/)

Both repository files were read before these links were included. The article code follows those implementations.

## Key takeaway

Reverse Polish Notation makes evaluation order explicit. A stack is a direct fit because each operator consumes the two most recent pending values and replaces them with one result. Once operand order and truncation toward zero are handled correctly, the algorithm is a single linear pass with linear worst-case auxiliary space.
