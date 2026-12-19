---
title: "LeetCode 155: Min Stack"
cover: cover.png
source: article.md
---

**Medium · Top Interview 150 · Stack / Design**

A normal stack can return its top element in constant time. The difficulty in Min Stack is keeping the smallest value available in constant time too, even after the current minimum is removed.

![Min Stack cover](assets/cover.png)

## The requirement changes the data structure

LeetCode 155 asks us to design a `MinStack` with four operations:

- `push(value)`: add a value to the top.
- `pop()`: remove the top value.
- `top()`: return the top value.
- `getMin()`: return the smallest value currently stored.

Every operation must run in **O(1)** time. The input values can range from `-2^31` to `2^31 - 1`. The problem also guarantees that `pop`, `top`, and `getMin` are called only when the stack is non-empty, and there can be up to `3 * 10^4` operations.

The official example is:

```text
Operations:
["MinStack","push","push","push","getMin","pop","top","getMin"]
Arguments:
[[],[-2],[0],[-3],[],[],[],[]]

Output:
[null,null,null,null,-3,null,0,-2]
```

The important detail is the final `getMin()`. After `-3` is removed, the minimum must return to `-2`. Remembering only the current minimum is not enough unless we also remember what the minimum was before `-3` arrived.

## Why a normal stack is not enough

A stack already gives us O(1) `push`, `pop`, and `top`. We could implement `getMin()` by scanning every value and tracking the smallest one.

That scan takes O(n) time for a stack containing n elements. It also repeats work every time the caller asks for the minimum. With up to 30,000 operations, a sequence containing many minimum queries can repeatedly traverse the same values.

We need to preserve enough information during `push` so that `getMin()` does not have to search later.

## Keep a minimum for every stack depth

Use two stacks:

1. `stack` stores the values pushed by the caller.
2. `mins` stores the minimum value at each corresponding depth.

When a value `x` is pushed, calculate:

\[
mins[i] = \min(x, mins[i-1])
\]

For the first element, the minimum is simply `x`.

The two stacks always have the same size. At every valid depth `i`, `mins[i]` is the smallest value in `stack[0..i]`. Because the top of `mins` represents the minimum across the entire current stack, `getMin()` only needs to read that top value.

When we pop, we remove one value from each stack. The previous minimum is already stored one position below the new top. There is no recalculation and no scan.

This is a useful pattern: store the answer to a repeated query as state while processing each update.

## Walk through the example

Start with two empty stacks. The top of each stack is shown on the right.

![Animated Min Stack operation trace](assets/min-stack-flow.gif)

The static version below shows the main state transitions if animation is unavailable.

![Static Min Stack state transitions](assets/min-stack-flow.png)

| Operation | `stack` | `mins` | Result |
|---|---|---|---|
| `push(-2)` | `[-2]` | `[-2]` | First value is the minimum |
| `push(0)` | `[-2, 0]` | `[-2, -2]` | Minimum remains `-2` |
| `push(-3)` | `[-2, 0, -3]` | `[-2, -2, -3]` | Minimum becomes `-3` |
| `getMin()` | `[-2, 0, -3]` | `[-2, -2, -3]` | Returns `-3` |
| `pop()` | `[-2, 0]` | `[-2, -2]` | Both top entries are removed |
| `top()` | `[-2, 0]` | `[-2, -2]` | Returns `0` |
| `getMin()` | `[-2, 0]` | `[-2, -2]` | Returns `-2` |

Notice what happens at `push(0)`. The auxiliary stack stores `-2`, not `0`. Each entry in `mins` is a prefix minimum, not a copy of the value at the same position.

At `push(-3)`, the new minimum becomes `-3`. When that entry is popped, the previous prefix minimum is exposed automatically. This is why the minimum can move backward correctly.

## Kotlin implementation

Source: [`kotlin/0155-min-stack.kt`](https://github.com/synchz/leetcode/blob/main/kotlin/0155-min-stack.kt)

```kotlin
// 155. Min Stack
// https://leetcode.com/problems/min-stack/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Keep a second stack where each entry is the smallest value seen so far at that
//   depth. Push the smaller of the new value and the current minimum, pop both
//   together, and read the minimum from the top of the second stack.
//
// Complexity: time O(1) per operation, space O(n)

class MinStack() {
    private val stack = ArrayDeque<Int>()
    private val mins = ArrayDeque<Int>()

    fun push(`val`: Int) {
        stack.addLast(`val`)
        mins.addLast(if (mins.isEmpty()) `val` else minOf(`val`, mins.last()))
    }

    fun pop() {
        stack.removeLast()
        mins.removeLast()
    }

    fun top(): Int = stack.last()

    fun getMin(): Int = mins.last()
}
```

`stack.addLast` and `mins.addLast` both append at the top. The first `push` initializes the minimum stack. Every later push compares the incoming value with `mins.last()` and records the smaller value.

The backtick around `val` is Kotlin syntax for using a keyword as an identifier. `ArrayDeque` provides efficient operations at both ends; this implementation consistently uses the last element as the stack top.

`pop()` removes from both deques in the same operation. `top()` reads the last value from the main stack, while `getMin()` reads the last prefix minimum. The class relies on the problem's non-empty-operation guarantee, so it does not add empty-stack checks.

## Python implementation

Source: [`python/0155-min-stack.py`](https://github.com/synchz/leetcode/blob/main/python/0155-min-stack.py)

```python
# 155. Min Stack
# https://leetcode.com/problems/min-stack/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Keep a second stack where each entry is the smallest value seen so far at that
#   depth. Push the smaller of the new value and the current minimum, pop both
#   together, and read the minimum from the top of the second stack.
#
# Complexity: time O(1) per operation, space O(n)

class MinStack:

    def __init__(self):
        self.stack = []
        self.mins = []

    def push(self, val: int) -> None:
        self.stack.append(val)
        self.mins.append(val if not self.mins else min(val, self.mins[-1]))

    def pop(self) -> None:
        self.stack.pop()
        self.mins.pop()

    def top(self) -> int:
        return self.stack[-1]

    def getMin(self) -> int:
        return self.mins[-1]
```

Python lists support amortized O(1) append and pop at the end. The minimum lookup uses `self.mins[-1]`, which reads the last element directly.

The conditional expression in `push` handles the empty state without a sentinel value. Once the first element is stored, every later entry compares the new value with the previous prefix minimum. `pop()` keeps both lists synchronized.

## The invariant that makes it correct

After every completed operation, the following invariant holds:

> The two stacks have equal lengths, and for every index `i`, `mins[i]` equals the minimum value in `stack[0..i]`.

We can establish this by induction.

**Base case:** Both stacks start empty. They have equal lengths, and there is no index for which the invariant could fail.

**Push:** Assume the invariant holds before pushing `x`. The implementation appends `x` to `stack`. It appends `x` to `mins` if the stack was empty; otherwise, it appends the smaller of `x` and the previous minimum. That value is exactly the minimum of the extended prefix. Earlier entries are unchanged, so the invariant still holds.

**Pop:** The implementation removes the last element from both stacks. Every remaining prefix is unchanged, and the corresponding minimum entry remains correct. Their lengths are still equal.

**Read operations:** `top()` returns the final element of `stack`. By the invariant, the final element of `mins` is the minimum of the entire current stack. Therefore, `getMin()` returns the correct minimum.

The invariant holds after every update, so both read operations return the required values.

## Complexity analysis

Let `n` be the number of elements currently stored in the Min Stack.

| Operation | Time | Reason |
|---|---:|---|
| `push` | O(1) | Append one value and one prefix minimum |
| `pop` | O(1) | Remove one value from each stack |
| `top` | O(1) | Read the final element |
| `getMin` | O(1) | Read the final prefix minimum |

The auxiliary space is **O(n)**. The main stack stores n values and the minimum stack stores n prefix minima, so the implementation uses two linear-size arrays/deques. The total storage remains O(n), not O(2n) in asymptotic notation.

For Python, list append is amortized O(1), so an individual append can occasionally trigger a resize. The operation is O(1) amortized. Kotlin's deque end operations provide constant-time access and updates for this usage.

## Edge cases worth checking

- **One element:** `push(7)`, `getMin()` returns `7`. After `pop()`, the stack is empty.
- **Increasing values:** `push(1)`, `push(2)`, `push(3)` produces `mins = [1, 1, 1]`. The minimum stays `1`.
- **Decreasing values:** `push(3)`, `push(2)`, `push(1)` produces `mins = [3, 2, 1]`. Each new value becomes the minimum.
- **Duplicate minimums:** `push(2)`, `push(1)`, `push(1)`, `pop()` must still return `1` from `getMin()`. This implementation stores a minimum at every depth, so duplicates are handled naturally.
- **Negative values and integer boundaries:** The comparison uses the actual values and does not rely on a sentinel such as `Int.MAX_VALUE`. The full stated integer range is supported.

## A common mistake: storing only the current minimum

A tempting implementation keeps one variable named `minimum`. When a smaller value arrives, it updates that variable. The problem appears when the current minimum is popped.

For example, push `5`, then `2`, then `1`. The current minimum is `1`. After popping `1`, the correct minimum is `2`, but a single variable does not contain enough information to recover it.

The auxiliary stack solves this by preserving the minimum at every depth. Removing the current top restores the previous state without extra work.

## An alternative: store only minimum changes

We can reduce auxiliary storage by keeping a second stack only when a new value is less than or equal to the current minimum. On pop, we compare the removed value with the current minimum and pop the auxiliary stack when they match.

That approach can use less space when minimum values change rarely. However, it needs careful handling of duplicate minimum values. The `<=` comparison is important: if the same minimum is pushed twice, both occurrences need to be represented so that popping one does not lose the other.

The prefix-minimum approach used here stores one extra integer per element. It is simpler to reason about because the two stacks always have the same size and are always popped together. For an interview implementation, I prefer that direct invariant over saving a few auxiliary entries.

## Takeaway

The key decision is to maintain information when the stack changes, rather than reconstructing it when a query arrives. A prefix minimum turns `getMin()` into a direct stack read, and synchronized pushes and pops make rollback automatic.

The same idea applies whenever a query depends on the current prefix of a sequence and updates arrive at one end. What other state could you cache alongside a stack to make a repeated query constant time?

## References

- [LeetCode 155: Min Stack](https://leetcode.com/problems/min-stack/)
- [Kotlin solution in synchz/leetcode](https://github.com/synchz/leetcode/blob/main/kotlin/0155-min-stack.kt)
- [Python solution in synchz/leetcode](https://github.com/synchz/leetcode/blob/main/python/0155-min-stack.py)
