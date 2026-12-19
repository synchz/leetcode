---
title: "LeetCode 129: Sum Root to Leaf Numbers"
cover: lc129-cover.png
source: article.md
---

**Medium · Top Interview 150 · Binary Tree · Depth-First Search**

![LeetCode 129 cover: a digit tree whose root-to-leaf paths form 495, 491, and 40, summing to 1026.](assets/lc129-cover.png)

A root-to-leaf path is a decimal number assembled one digit at a time. The implementation does not need to store the path as a string or revisit it after reaching a leaf. Carry the numeric prefix while traversing, then add it to the answer when the current node has no children.

This solution uses iterative preorder DFS. Every stack entry contains a node and the number formed before visiting that node.

## Problem statement

Given the root of a binary tree whose nodes contain digits from `0` through `9`, interpret every root-to-leaf path as a decimal number and return the sum of those numbers.

For example, the path `1 -> 2 -> 3` represents `123`. A leaf is a node with neither a left nor a right child.

**Example 1**

```text
Input:  root = [1,2,3]
Output: 25

Paths:
1 -> 2 = 12
1 -> 3 = 13

12 + 13 = 25
```

**Example 2**

```text
Input:  root = [4,9,0,5,1]
Output: 1026

Paths:
4 -> 9 -> 5 = 495
4 -> 9 -> 1 = 491
4 -> 0     = 40

495 + 491 + 40 = 1026
```

The constraints are small but important:

- The tree contains between `1` and `1000` nodes.
- Each node value is a digit from `0` to `9`.
- The tree depth is at most `10`.
- The final sum fits in a signed 32-bit integer.

The node count tells us that visiting every node is inexpensive. The depth bound also keeps each path number small. The right approach should process each node once and avoid building temporary strings for every path.

## Build the number as the traversal moves

Suppose the current path has already produced `49`, and the next node contains digit `5`. Appending a decimal digit means shifting the existing number one place to the left and inserting the new digit:

\[
\text{next} = \text{previous} \times 10 + \text{digit}
\]

So:

\[
49 \times 10 + 5 = 495
\]

The same operation works at every depth. The root starts with a prefix of `0`, so visiting a root with value `4` produces `0 * 10 + 4 = 4`.

There is no need to keep a mutable path shared between branches. Each child receives the numeric prefix computed at its parent. The left and right branches therefore carry independent values, even though they share the same ancestor.

### Why the leaf check matters

A node contributes to the answer only after its complete root-to-leaf path has been formed. An internal node is only a prefix. Adding its value early would count numbers that are not complete paths.

A leaf is identified by both child references being absent:

```kotlin
if (left == null && right == null) total += num
```

A node with only one child is not a leaf. Its path must continue through that child.

## Why use an explicit stack?

A recursive DFS is a natural solution: pass the current prefix into each recursive call and return the sum from the children. That is concise, but it uses the language call stack to retain traversal state.

The supplied implementations use an explicit stack instead. Each entry is a pair:

```text
(node, previousNumber)
```

This makes the state visible. When a node is popped, its digit is appended, the leaf condition is checked, and its children are pushed with the updated prefix.

The implementations push the right child before the left child. Since the stack is last-in, first-out, the left child is processed first. That preserves the usual left-to-right preorder traversal. The final sum would be the same if the order were reversed, but matching the traversal order makes the dry run easier to compare with the code.

## Walk through the example

Use the second official example:

```text
        4
       / \
      9   0
     / \
    5   1
```

The stack is written from bottom to top. The rightmost entry is the next one removed.

![Static trace of LeetCode 129 showing the tree, three completed path numbers, stack states, and running total.](assets/lc129-flow-trace.png)

| Operation | Calculation | Stack after pushing children | Total |
|---|---|---|---:|
| Initialize | Push `(4, 0)` | `[(4, 0)]` | 0 |
| Visit `4` | `0 * 10 + 4 = 4` | `[(0, 4), (9, 4)]` | 0 |
| Visit `9` | `4 * 10 + 9 = 49` | `[(0, 4), (1, 49), (5, 49)]` | 0 |
| Visit `5` | `49 * 10 + 5 = 495` | `[(0, 4), (1, 49)]` | 495 |
| Visit `1` | `49 * 10 + 1 = 491` | `[(0, 4)]` | 986 |
| Visit `0` | `4 * 10 + 0 = 40` | `[]` | 1026 |

At node `4`, the prefix becomes `4`. The implementation pushes its right child `(0, 4)` and then its left child `(9, 4)`. The left child is therefore popped first.

At node `9`, the prefix becomes `49`. Its children are both leaves, so the stack receives `(1, 49)` and then `(5, 49)`. Node `5` is visited first and contributes `495`. Node `1` contributes `491`.

After that left subtree is complete, the pending entry `(0, 4)` is popped. The digit `0` is still a real digit in the path, so the arithmetic is `4 * 10 + 0 = 40`. That leaf contributes the final amount.

The stack is empty, and the accumulated sum is `1026`.

![Animated DFS flow for LeetCode 129. The active traversal step, decimal prefix, pending stack, and running total change across the worked example.](assets/lc129-operation-flow.gif)

*The animation follows the same push and pop order as the Kotlin and Python implementations. Each leaf updates the running total once.*

## Kotlin implementation

File: [`kotlin/0129-sum-root-to-leaf-numbers.kt`](https://github.com/synchz/leetcode/blob/main/kotlin/0129-sum-root-to-leaf-numbers.kt)

```kotlin
class Solution {
    fun sumNumbers(root: TreeNode?): Int {
        if (root == null) return 0
        var total = 0
        val stack = ArrayDeque<Pair<TreeNode, Int>>()
        stack.add(Pair(root, 0))
        while (stack.isNotEmpty()) {
            val (node, prev) = stack.removeLast()
            val num = prev * 10 + node.`val`
            val left = node.left
            val right = node.right
            if (left == null && right == null) total += num
            if (right != null) stack.add(Pair(right, num))
            if (left != null) stack.add(Pair(left, num))
        }
        return total
    }
}
```

`ArrayDeque` is used as a stack. `add` pushes an entry, and `removeLast` pops the most recently added entry. The pair keeps the path prefix beside the node, so no global accumulator needs to be restored when traversal moves between branches.

The local `left` and `right` references make the leaf test and child pushes explicit. Pushing right before left is intentional: left is then removed first.

## Python implementation

File: [`python/0129-sum-root-to-leaf-numbers.py`](https://github.com/synchz/leetcode/blob/main/python/0129-sum-root-to-leaf-numbers.py)

```python
class Solution:
    def sumNumbers(self, root: Optional[TreeNode]) -> int:
        if not root:
            return 0
        total = 0
        stack = [(root, 0)]
        while stack:
            node, prev = stack.pop()
            num = prev * 10 + node.val
            if not node.left and not node.right:
                total += num
            if node.right:
                stack.append((node.right, num))
            if node.left:
                stack.append((node.left, num))
        return total
```

Python lists provide the stack operations here. `append` pushes and `pop` removes the last entry. Tuple unpacking reads the node and its previous prefix together.

The Kotlin and Python versions follow the same operation order. Their differences are language-level syntax: Kotlin uses `ArrayDeque` and nullable child checks, while Python uses a list and truth-value checks for `None`.

## Correctness

The key invariant is:

**Whenever an entry `(node, prev)` is popped, `prev` is exactly the decimal number represented by the path from the root to the parent of `node`.**

For the root, the path before the root is empty, represented by `0`. Therefore the initial entry `(root, 0)` satisfies the invariant.

When the entry is popped, the algorithm computes:

\[
\text{num} = \text{prev} \times 10 + \text{node.val}
\]

Appending the current node's digit to the parent's prefix produces exactly the number represented by the path from the root through the current node.

If the node is a leaf, that path is complete and the algorithm adds `num` to `total`. If it is not a leaf, the algorithm pushes each existing child with `num` as its prefix. The invariant therefore holds for both child entries.

Every non-null node is pushed once by its parent (the root is pushed once during initialization) and popped once. A leaf is recognized exactly when both child references are null, so every root-to-leaf number is added once. No internal prefix is added. Once the stack is empty, every root-to-leaf path has been processed, and `total` is the required sum.

## Complexity analysis

Let:

- \(n\) be the number of nodes.
- \(h\) be the maximum number of nodes on a root-to-leaf path.

**Time: \(O(n)\).** Every node is pushed once and popped once. Each pop performs constant work: one multiplication and addition, a leaf check, and at most two child pushes. The total work is linear in the number of nodes.

**Auxiliary space: \(O(h)\).** The stack stores pending nodes along the active DFS frontier. In a binary tree, this is bounded by the tree height. Each entry also carries one integer prefix. The algorithm does not allocate a separate path list or a collection of all completed numbers.

For a balanced tree, the stack is proportional to its height, \(O(\log n)\). For a skewed tree, the height can be \(O(n)\). The official constraint limits the depth to `10`, but the general complexity remains \(O(h)\).

The returned integer is output storage and is not counted as auxiliary space.

## Edge cases and implementation details

**A single node**

```text
root = [7]
```

The root is also a leaf. The prefix becomes `7`, and the answer is `7`.

**A zero digit inside a path**

```text
    4
     \
      0
```

The path represents `40`, not `4`. Multiplying by ten before adding the digit preserves the zero.

**A root whose value is zero**

```text
    0
     \
      5
```

The resulting path number is `5`. Leading zeroes do not change the numeric value, and the arithmetic handles them without special logic.

**A node with only one child**

That node is not a leaf. Continue through the existing child and add the number only when the path reaches a node with no children.

**An empty root**

The implementations return `0` before initializing the stack. The published constraints specify at least one node, but the guard makes the method safe for a nullable root.

**Integer range**

The problem guarantees that the final sum fits in a 32-bit integer. With a maximum depth of ten and digits from zero through nine, an individual path number also fits in a signed 32-bit integer. The implementation can therefore use `Int` in Kotlin and the normal integer type in Python without additional numeric handling for the stated constraints.

## Common mistakes

- **Adding every visited prefix.** Internal nodes do not represent complete root-to-leaf paths. Add only at leaves.
- **Checking only one child.** A node with a missing left child may still have a right child, and vice versa. A leaf has neither.
- **Appending a digit with addition alone.** `prev + digit` does not shift the existing digits. Use `prev * 10 + digit`.
- **Sharing a mutable path number across branches.** A prefix belongs to one traversal state. Store it with each stack entry so sibling paths cannot overwrite each other.
- **Pushing left before right while expecting left-first traversal.** A LIFO stack would process the right child first. The result remains correct, but the observed traversal order changes.

## When this pattern is useful

The same state-carrying DFS works whenever a node's answer depends on the state accumulated along the path from the root. Examples include path sums, tracking minimum or maximum values along a path, carrying bit masks, and building encoded identifiers from parent to child.

The important design decision is where the state belongs. If each branch needs its own copy, put that state in the stack entry (or recursive call arguments). This avoids backtracking bugs caused by shared mutable state.

For this problem, the state is only one integer. The update is constant time, and a leaf is the single point where a path becomes a complete contribution to the answer.

## References

- [LeetCode 129: Sum Root to Leaf Numbers](https://leetcode.com/problems/sum-root-to-leaf-numbers/)
- [Kotlin solution in synchz/leetcode](https://github.com/synchz/leetcode/blob/main/kotlin/0129-sum-root-to-leaf-numbers.kt)
- [Python solution in synchz/leetcode](https://github.com/synchz/leetcode/blob/main/python/0129-sum-root-to-leaf-numbers.py)
- [Repository README](https://github.com/synchz/leetcode)

---

*The diagrams are original programmatic teaching visuals generated from the same example and traversal order used in the code. They are not screenshots or recordings of a LeetCode execution.*
