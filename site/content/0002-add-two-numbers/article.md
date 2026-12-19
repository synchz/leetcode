---
title: "LeetCode 2: Add Two Numbers"
cover: cover.png
source: article.md
---

**Medium · Top Interview 150 · Linked List · Math**

Two linked lists represent non-negative integers. Each node stores one decimal digit, and the digits appear in reverse order. Return a new linked list containing their sum in the same reversed representation.

The useful observation is that the lists already put the least significant digit first. We can perform ordinary column addition while walking forward through both lists.

![Add Two Numbers cover](assets/cover.png)

## Problem statement

Given two non-empty linked lists `l1` and `l2`, add the numbers they represent and return the sum as a linked list. Each node contains one digit from `0` through `9`. The most significant digit is at the tail.

```text
l1 = [2, 4, 3]   represents 342
l2 = [5, 6, 4]   represents 465

342 + 465 = 807
result = [7, 0, 8]
```

The output is also reversed. The first result node stores the ones digit, `7`.

**Constraints**

- Each input list contains between 1 and 100 nodes.
- `0 <= Node.val <= 9`.
- Neither represented number has leading zeroes, except the number zero itself.

The maximum length matters when considering integer conversion, but the linked-list solution does not depend on a language's integer width.

Official problem: [LeetCode 2. Add Two Numbers](https://leetcode.com/problems/add-two-numbers/).

## Recognize the useful property

A normal written number places its most significant digit first. These lists do the opposite:

```text
Number:  342
List:    2 -> 4 -> 3
Place:   1s   10s  100s
```

Addition starts at the ones place and moves left. The list already exposes digits in exactly that order. At each position, only three values matter: the current digit from the first list, the current digit from the second list, and the carry from the previous position. A missing input node contributes zero.

Let `a` and `b` be the current digits and `carry` the incoming carry.

\[
s = a + b + carry
\]

\[
digit = s \bmod 10
\]

\[
carry = \lfloor s / 10 \rfloor
\]

Since each input digit is at most 9 and the incoming carry is at most 1, the largest possible sum is 19. Therefore, each output digit is between 0 and 9, and the carry is either 0 or 1.

## Why integer conversion is not the best fit

A tempting approach is to read each list into an integer, add the integers, and convert the result back into a list. That discards the useful representation the problem already provides.

It also makes correctness depend on numeric representation. Python integers grow as needed, but fixed-width integer types in languages such as Kotlin can overflow for sufficiently long inputs. The constraint allows up to 100 digits, far beyond a 32-bit integer and beyond a 64-bit signed integer.

Digit-by-digit addition avoids that issue. It uses constant-sized arithmetic values and works directly with the linked lists.

## Build the result with a dummy head

The output list does not exist yet. A dummy node gives us a stable starting point:

```text
dummy -> null
          ^
         tail
```

`tail` always points to the last node in the result. When a digit is ready, append it through `tail.next`, then move `tail` to the node just created. The first append is no different from every later append.

Without the dummy node, the implementation would need a separate branch to initialize the result head and another path for subsequent nodes. The dummy node is not part of the returned answer. Return `dummy.next`.

## Algorithm

Initialize two traversal references, one for each input list, and set `carry` to zero.

Repeat while at least one input node remains or the carry is nonzero:

1. Read each available node value. Treat a missing node as zero.
2. Add both values and the incoming carry.
3. Calculate the next carry and the output digit.
4. Append a new node containing that digit.
5. Advance each input reference if it currently points to a node.

When both input lists are exhausted and no carry remains, return `dummy.next`.

The loop condition is part of the algorithm, not just a convenient guard. If it checked only the two input references, it would stop before writing a final carry.

## Worked example: 342 + 465

Input lists:

```text
l1: 2 -> 4 -> 3
l2: 5 -> 6 -> 4
```

The animation follows the same addition order as the implementation. It shows the active operation, carry and output list as each digit is appended.

![Animated addition flow](assets/add-two-numbers-flow.gif)

If your Markdown renderer does not animate GIFs, use the [static flowchart fallback](assets/add-two-numbers-flow-fallback.png).

| Position | First digit | Second digit | Carry in | Sum | Output digit | Carry out |
|---|---:|---:|---:|---:|---:|---:|
| Ones | 2 | 5 | 0 | 7 | 7 | 0 |
| Tens | 4 | 6 | 0 | 10 | 0 | 1 |
| Hundreds | 3 | 4 | 1 | 8 | 8 | 0 |

After the ones position, the result is `7`.

At the tens position, `4 + 6` produces 10. The current node must contain `0`, while the carry `1` moves to the hundreds position. Appending 10 directly would violate the one-digit-per-node representation.

At the hundreds position, the carry is included: `3 + 4 + 1 = 8`. Both lists are now exhausted and the carry is zero, so the algorithm stops. The returned list is `7 -> 0 -> 8`, representing 807.

## The important boundary case: a carry after both lists end

Consider:

```text
l1 = [9, 9, 9]
l2 = [1]
```

| Iteration | First digit | Second digit | Carry in | Sum | Appended | Carry out |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 9 | 1 | 0 | 10 | 0 | 1 |
| 2 | 9 | 0 | 1 | 10 | 0 | 1 |
| 3 | 9 | 0 | 1 | 10 | 0 | 1 |
| 4 | 0 | 0 | 1 | 1 | 1 | 0 |

After the third iteration, both input references are null. The result is not complete because `carry` is still 1. The fourth iteration appends the final node.

```text
Input:  9 -> 9 -> 9
        1

Output: 0 -> 0 -> 0 -> 1
```

This is why the loop must include `carry != 0`.

## Kotlin implementation

The following is the supplied repository implementation. The code is kept unchanged.

```kotlin
class Solution {
    fun addTwoNumbers(l1: ListNode?, l2: ListNode?): ListNode? {
        val dummy = ListNode(0)
        var tail = dummy
        var a = l1
        var b = l2
        var carry = 0
        while (a != null || b != null || carry != 0) {
            val sum = (a?.`val` ?: 0) + (b?.`val` ?: 0) + carry
            carry = sum / 10
            tail.next = ListNode(sum % 10)
            tail = tail.next!!
            a = a?.next
            b = b?.next
        }
        return dummy.next
    }
}
```

### Kotlin details worth noticing

- `ListNode?` makes the traversal references nullable. The input nodes are not modified.
- `a?.`val` ?: 0` reads the node value when `a` exists and substitutes zero otherwise. The backticks are required because the node property is named `val`, a Kotlin keyword.
- `sum / 10` performs integer division because `sum` is an integer. It produces the carry.
- `sum % 10` produces the digit stored in the new node.
- `tail.next!!` asserts that the assignment just made produced a non-null next node. It is safe under this local sequence: the code assigns a `ListNode` immediately before dereferencing `tail.next`.
- `a = a?.next` and `b = b?.next` advance each list independently. Advancing a list that has ended leaves its reference null.

The order of operations is deliberate. The sum uses the incoming carry. The new carry is calculated before the next iteration, and the output node is linked before `tail` advances.

Repository file: [kotlin/0002-add-two-numbers.kt](https://github.com/synchz/leetcode/blob/main/kotlin/0002-add-two-numbers.kt).

## Python implementation

The following is the supplied repository implementation. The code is kept unchanged.

```python
class Solution:
    def addTwoNumbers(self, l1: Optional[ListNode], l2: Optional[ListNode]) -> Optional[ListNode]:
        dummy = ListNode(0)
        tail = dummy
        carry = 0
        while l1 or l2 or carry:
            total = (l1.val if l1 else 0) + (l2.val if l2 else 0) + carry
            carry, digit = divmod(total, 10)
            tail.next = ListNode(digit)
            tail = tail.next
            l1 = l1.next if l1 else None
            l2 = l2.next if l2 else None
        return dummy.next
```

### Python details worth noticing

- `Optional[ListNode]` describes a reference that may contain a node or `None`. LeetCode supplies the `ListNode` definition and required imports in its execution environment.
- `l1.val if l1 else 0` handles a list that has already ended. The same expression is used for `l2`.
- `divmod(total, 10)` returns the quotient and remainder together. The assignment `carry, digit = ...` matches that order.
- Python integers do not overflow at the 32-bit or 64-bit boundaries, but this solution does not need to construct the represented integer at all.
- The traversal advances each reference only when it is non-null. Once a reference becomes `None`, it remains there.

Repository file: [python/0002-add-two-numbers.py](https://github.com/synchz/leetcode/blob/main/python/0002-add-two-numbers.py).

## Correctness argument

We can establish correctness with a loop invariant.

**Invariant:** At the start of each iteration, the result list contains exactly the digits already computed for the lower decimal positions, in reverse order. `carry` is the carry produced by adding those processed positions. The two traversal references point to the next unprocessed positions in their respective inputs.

Initially, no positions have been processed. The result list is empty and the carry is zero, so the invariant holds.

For the next position, a missing input node contributes zero. The algorithm adds the two current digits and the incoming carry. By decimal division, `sum % 10` is exactly the digit for this position, and integer division by ten is exactly the carry for the next position. Appending that digit and advancing the input references therefore preserves the invariant.

The loop terminates only when both inputs are exhausted and the carry is zero. At that point, every input position has been processed and no higher position remains to be written. By the invariant, the result list contains every digit of the sum in reverse order. Returning `dummy.next` returns exactly that list.

## Complexity analysis

Let `m` be the number of nodes in `l1`, `n` the number of nodes in `l2`, and `k` the number of nodes in the output.

The loop processes the longer input and may execute one extra time for a final carry:

\[
T(m,n) = O(\max(m,n) + 1) = O(\max(m,n))
\]

Each iteration performs a fixed number of arithmetic operations, pointer reads and pointer assignments. Appending a node is constant time because the `tail` reference is maintained. There is no repeated traversal of the output list.

The output contains at most:

\[
k \leq \max(m,n) + 1
\]

nodes. The extra node is needed only when the final addition produces a carry.

**Auxiliary space:** \(O(1)\). The algorithm uses a fixed number of references and integer variables, independent of input length.

**Output space:** \(O(\max(m,n))\). The newly allocated result list stores the sum. Some interview explanations report \(O(1)\) auxiliary space while excluding the required output; others include the returned list and report \(O(\max(m,n))\) total space. State which convention you are using.

The input lists are not changed, and the output is built using new nodes.

## Common mistakes

- **Stopping when both lists end.** This loses the final carry. Include `carry` in the loop condition.
- **Appending the full sum.** A node stores one digit, not a two-digit value. Append `sum % 10` and propagate `sum / 10`.
- **Forgetting the incoming carry.** The carry belongs to the current column's sum.
- **Assuming equal list lengths.** The shorter list contributes zero after it ends. Keep traversing the longer list.
- **Returning the dummy node.** The dummy node is only a construction aid. Return `dummy.next`.
- **Moving the tail before linking.** Append through the current tail first, then advance it.

## Edge cases to check

| Input `l1` | Input `l2` | Expected output | What it checks |
|---|---|---|---|
| `[0]` | `[0]` | `[0]` | Zero plus zero |
| `[9]` | `[1]` | `[0, 1]` | Final carry creates a node |
| `[1, 8]` | `[0]` | `[1, 8]` | One list is longer |
| `[9, 9, 9]` | `[1]` | `[0, 0, 0, 1]` | Carry propagates across positions |
| `[2, 4, 3]` | `[5, 6, 4]` | `[7, 0, 8]` | Standard example |

The official third example also exercises unequal lengths and a carry that propagates through several positions:

```text
l1 = [9, 9, 9, 9, 9, 9, 9]
l2 = [9, 9, 9, 9]
output = [8, 9, 9, 9, 0, 0, 0, 1]
```

## Interview follow-up: what if the digits are not reversed?

LeetCode 445, [Add Two Numbers II](https://leetcode.com/problems/add-two-numbers-ii/), stores the most significant digit first.

That changes the traversal problem. A singly linked list cannot move backward from the tail, so the ones digit is no longer available at the head.

A common solution uses stacks. Push the digits from both lists, then pop from the stacks to process the least significant digits first. Build the answer by prepending each new digit. The carry calculation is unchanged; only the way digits are accessed and the result is assembled changes.

The arithmetic is the same, but the representation determines the data structure needed to process digits in the correct order.

## References

- [LeetCode 2: Add Two Numbers](https://leetcode.com/problems/add-two-numbers/)
- [LeetCode 445: Add Two Numbers II](https://leetcode.com/problems/add-two-numbers-ii/)
- [Kotlin solution in synchz/leetcode](https://github.com/synchz/leetcode/blob/main/kotlin/0002-add-two-numbers.kt)
- [Python solution in synchz/leetcode](https://github.com/synchz/leetcode/blob/main/python/0002-add-two-numbers.py)
- [LeetCode official editorial](https://leetcode.com/problems/add-two-numbers/editorial/)

---

*Article package for synchz.github.io/leetcode. The solution code blocks above match the supplied Kotlin and Python implementations.*
