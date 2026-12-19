---
title: "LeetCode 124: Binary Tree Maximum Path Sum"
cover: cover.png
source: article.md
---

**Hard · Top Interview 150 · Trees · Depth-First Search · Dynamic Programming**

A maximum path can start at any node, finish at any node, and turn once at an internal node. That last detail changes what a subtree is allowed to return to its parent.

For each node, the solution calculates two different values:

- The best path that starts at the node and travels downward through at most one child. This value can be extended by the parent.
- The best complete path whose highest point is the current node. This path may use both child subtrees, so it can update the answer but cannot be extended upward.

The implementations below compute those values in reverse traversal order. They use an explicit stack and a node-to-gain map, avoiding recursive call-stack depth on a tree that can contain 30,000 nodes.

![Cover: a binary tree with a highlighted path passing through its center and the two gain equations](assets/cover.png)

## Problem statement

Given the root of a non-empty binary tree, return the largest sum among all non-empty paths. A path is a sequence of connected nodes, and no node may appear more than once. The path does not have to include the root.

A path can move upward from a child to an ancestor and then downward into another child subtree. It cannot branch into three directions or visit a node twice.

### Example 1

```text
Input:  root = [1,2,3]

       1
      / \
     2   3

Output: 6
Path:   2 -> 1 -> 3
Sum:    2 + 1 + 3 = 6
```

### Example 2

```text
Input:  root = [-10,9,20,null,null,15,7]

          -10
          /  \
         9    20
             /  \
            15   7

Output: 42
Path:   15 -> 20 -> 7
Sum:    15 + 20 + 7 = 42
```

The second example matters because the best path does not contain the root. A solution that only computes a path starting at the root will miss the answer.

### Constraints

- The number of nodes is between `1` and `30,000`.
- Each node value is between `-1,000` and `1,000`.

The node limit makes an approach that repeatedly explores paths from many starting nodes too expensive. The target is one constant amount of work per node.

Official problem: [LeetCode 124. Binary Tree Maximum Path Sum](https://leetcode.com/problems/binary-tree-maximum-path-sum/).

## The key decision: what can a parent extend?

Consider a node `x` with left and right child subtrees. Let:

- `L` be the best downward gain available from the left child.
- `R` be the best downward gain available from the right child.
- `v` be the value stored at `x`.

A path that bends at `x` can include both sides:

\[
through(x) = v + \max(0,L) + \max(0,R)
\]

This is a complete path candidate. It may be the global answer, so compare it with the best answer seen so far.

The value returned to the parent has a different shape:

\[
gain(x) = v + \max(\max(0,L),\max(0,R))
\]

Only one child side can be returned. If the parent connected both the left and right gains from `x`, the resulting path would branch at `x` and would no longer be a simple path.

The `max(0, ...)` operation means a negative child contribution is optional and should be omitted. It does not mean that the whole answer can be zero. The path must contain at least one node, which is why the global answer starts at negative infinity (or `Int.MIN_VALUE`).

![The local path through a node may use both child gains, while the upward gain keeps only one](assets/path-shapes.png)

## Why a straightforward recursive solution is not the chosen implementation

The common tree-DP formulation uses postorder DFS. A recursive helper computes each child gain, updates a shared maximum using both gains, and returns the one-sided gain.

That recurrence is linear and concise. However, a skewed tree can have a height equal to its node count. With up to 30,000 nodes, relying on the language runtime's call stack is an unnecessary risk. Python can raise `RecursionError`; JVM stack capacity is also finite and depends on runtime settings.

The supplied implementations keep the same postorder dependency without recursion:

1. Traverse the tree iteratively and append each visited node to `order`.
2. Process `order` in reverse.
3. When a node is processed, its children have already had their gains stored in `gain`.

The first traversal is parent-before-descendant. Reversing it guarantees descendant-before-parent. This is enough for the dynamic-programming dependency; the list does not need to be a textbook recursive postorder sequence.

## Iterative postorder, step by step

The stack is used only to collect a traversal order. The map stores the downward gain for each node after that node is evaluated.

```text
order = []
stack = [root]

while stack is not empty:
    node = stack.pop()
    order.append(node)
    push node.left if it exists
    push node.right if it exists

for node in reverse(order):
    left  = max(gain[node.left],  0)
    right = max(gain[node.right], 0)

    best = max(best, node.value + left + right)
    gain[node] = node.value + max(left, right)
```

A missing child has no stored gain, so the lookup defaults to zero. The clamp also removes a negative gain from an existing child.

### Worked trace: `[-10,9,20,null,null,15,7]`

The iterative collection visits the nodes in this order:

```text
order:         -10, 20, 7, 15, 9
reverse(order): 9, 15, 7, 20, -10
```

The exact left/right processing order among siblings is not important. What matters is that every child is processed before its parent.

| Node | Left gain | Right gain | Through-node candidate | Gain stored for parent | Best so far |
|---:|---:|---:|---:|---:|---:|
| 9 | 0 | 0 | 9 | 9 | 9 |
| 15 | 0 | 0 | 15 | 15 | 15 |
| 7 | 0 | 0 | 7 | 7 | 15 |
| 20 | 15 | 7 | 42 | 35 | 42 |
| -10 | 9 | 35 | 34 | 25 | 42 |

At node `20`, the complete path candidate is `15 + 20 + 7 = 42`. Its upward gain is only `20 + max(15, 7) = 35`, because a parent can connect to one side of the path, not both.

At root `-10`, the best candidate through the root is `-10 + 9 + 35 = 34`. That does not replace `42`. The path through node `20` remains the answer even though it does not include the root.

The animation below follows this reverse-order evaluation. The highlighted node is the one currently being processed, and the table values evolve as child gains become available.

![Animated reverse-order evaluation of the example tree](assets/maximum-path-sum-flow.gif)

## Kotlin implementation

File: [`kotlin/0124-binary-tree-maximum-path-sum.kt`](https://github.com/synchz/leetcode/blob/main/kotlin/0124-binary-tree-maximum-path-sum.kt)

```kotlin
class Solution {
    fun maxPathSum(root: TreeNode?): Int {
        if (root == null) return 0
        val order = ArrayList<TreeNode>()
        val stack = ArrayDeque<TreeNode>()
        stack.add(root)
        while (stack.isNotEmpty()) {
            val node = stack.removeLast()
            order.add(node)
            node.left?.let { stack.add(it) }
            node.right?.let { stack.add(it) }
        }
        val gain = HashMap<TreeNode, Int>()
        var best = Int.MIN_VALUE
        for (i in order.indices.reversed()) {
            val node = order[i]
            val left = maxOf(gain[node.left] ?: 0, 0)
            val right = maxOf(gain[node.right] ?: 0, 0)
            best = maxOf(best, node.`val` + left + right)
            gain[node] = node.`val` + maxOf(left, right)
        }
        return best
    }
}
```

### What each structure is doing

- `order` retains every node in parent-before-descendant order.
- `stack` makes collection iterative. `removeLast()` and `add()` use the end of the deque as a stack.
- `gain` associates a node with the best downward path beginning at that node.
- `best` records the maximum complete path found anywhere in the tree.

`gain[node.left] ?: 0` handles an absent left child. `maxOf(..., 0)` then discards a negative contribution. The same operation is applied to the right child.

The order of the final two statements is intentional. First, `best` considers a path that may use both child gains. Then `gain[node]` stores only one side for the parent.

`Int.MIN_VALUE` is important for all-negative input. Initializing `best` to zero would incorrectly allow an empty path to beat every valid non-empty path.

### Kotlin-specific note

`TreeNode` instances are used as keys in `HashMap`. The standard LeetCode node type uses object identity for equality and hashing, so each node has its own gain entry. Do not replace this with a map keyed only by `node.val`: duplicate values are valid and distinct nodes must remain distinct.

The problem's numeric bounds are safe for Kotlin `Int`. At most 30,000 nodes can contribute, each with absolute value at most 1,000, so even the largest possible magnitude is bounded by 30,000,000, well within the 32-bit signed integer range.

## Python implementation

File: [`python/0124-binary-tree-maximum-path-sum.py`](https://github.com/synchz/leetcode/blob/main/python/0124-binary-tree-maximum-path-sum.py)

```python
class Solution:
    def maxPathSum(self, root: Optional[TreeNode]) -> int:
        if not root:
            return 0
        order = []
        stack = [root]
        while stack:
            node = stack.pop()
            order.append(node)
            if node.left:
                stack.append(node.left)
            if node.right:
                stack.append(node.right)
        gain = {}
        best = float("-inf")
        for node in reversed(order):
            left = max(gain.get(node.left, 0), 0)
            right = max(gain.get(node.right, 0), 0)
            best = max(best, node.val + left + right)
            gain[node] = node.val + max(left, right)
        return best
```

The Python list is the explicit stack. `pop()` removes the last element, and `reversed(order)` processes descendants before their parents.

`gain.get(node.left, 0)` returns zero when the child is absent or has no entry. In this traversal, a present child has already been processed, so the default is specifically the missing-child case.

`float("-inf")` is used as the initial answer so that the first actual node candidate wins even when every node is negative. Since every candidate is an integer, `best` becomes an integer after the first update and the method returns an integer.

As in Kotlin, the dictionary keys are node objects, not node values. The standard LeetCode `TreeNode` class uses object identity by default.

## Correctness argument

We can establish correctness by induction over the reverse traversal order.

**Invariant:** When a node `x` is processed, `gain` contains the correct maximum downward gain for each existing child of `x`, and `best` is the maximum complete path sum among all nodes already processed.

**Base case:** A leaf has no children. Both child contributions are zero. Its only downward path is the leaf itself, so the algorithm stores `gain[x] = x.val` and considers `x.val` as a complete path candidate. The invariant holds.

**Inductive step:** Assume the invariant holds for the children of `x`. Any downward path starting at `x` must continue through at most one child. Taking the larger non-negative child gain therefore produces the maximum valid downward path, and adding `x.val` gives the correct `gain[x]`.

A path whose highest node is `x` can use a downward path from the left child, the node itself, and a downward path from the right child. The algorithm clamps each child gain at zero and evaluates exactly that sum. Any path in a tree has a unique highest node relative to the root, so considering this candidate at every node covers every possible path. Updating `best` therefore preserves the maximum complete path seen so far.

Because reverse traversal processes every child before its parent, the induction applies to every node. After the final node, `best` is the maximum path sum in the entire tree.

## Complexity analysis

Let `n` be the number of nodes and `h` the height of the tree.

| Work | Time | Additional space |
|---|---:|---:|
| Collect all nodes | `O(n)` | `O(n)` for `order`, plus `O(h)` to `O(n)` for `stack` |
| Evaluate reverse order | `O(n)` expected | `O(n)` for `gain` |
| Total | **`O(n)` expected** | **`O(n)`** |

Each node is pushed once, popped once, appended once, and evaluated once. Each evaluation performs a constant number of map operations. Hash-map lookup and insertion are expected `O(1)`; pathological hash behavior can degrade individual operations, so the expected-time qualification is appropriate.

The auxiliary space is `O(n)`: `order` and `gain` each retain one entry per node, while the explicit traversal stack is bounded by the tree size. The output is a single integer and uses `O(1)` space.

A recursive implementation would also take `O(n)` time, but its call stack uses `O(h)` space and can fail on a sufficiently deep tree. This iterative version trades an explicit `O(n)` order list and map for predictable traversal depth.

## Edge cases worth checking

| Tree | Expected result | Reason |
|---|---:|---|
| `[5]` | `5` | A single node is a valid path. |
| `[-3]` | `-3` | The answer cannot be an empty path with sum zero. |
| `[-10,9,20,null,null,15,7]` | `42` | The best path is entirely below the root. |
| `[2,-1,-2]` | `2` | Both negative child gains are excluded. |
| `[1,2,3]` | `6` | The best path uses both child sides through the root. |
| A chain of 30,000 nodes | Depends on values | The iterative traversal avoids recursive call-stack depth. |

### A common incorrect update

This line is correct for the global candidate:

```python
best = max(best, node.val + left + right)
```

This line is correct for the parent-facing gain:

```python
gain[node] = node.val + max(left, right)
```

Returning `node.val + left + right` would allow a parent to extend a path that already branches at the current node. A path cannot branch twice while remaining a simple path. The two formulas solve different subproblems and should not be merged.

Another common bug is to clamp the complete candidate itself to zero. That loses the correct answer when all values are negative. Clamp child contributions, not the required non-empty path.

## When this pattern is useful

This is a tree dynamic-programming pattern where each node computes:

1. A value that can be composed with its parent.
2. A local candidate that may be globally optimal but cannot be propagated unchanged.

The same distinction appears in problems where a structure may join two branches locally, while an enclosing structure can accept only one continuation. When designing a tree recurrence, write down what the parent is allowed to connect before deciding what the child should return.

For this problem, the rule is precise: one branch travels upward; two branches are allowed only in the completed path centered at the current node.

## References

- [Official LeetCode problem](https://leetcode.com/problems/binary-tree-maximum-path-sum/)
- [Kotlin solution in synchz/leetcode](https://github.com/synchz/leetcode/blob/main/kotlin/0124-binary-tree-maximum-path-sum.kt)
- [Python solution in synchz/leetcode](https://github.com/synchz/leetcode/blob/main/python/0124-binary-tree-maximum-path-sum.py)

The Kotlin and Python listings in this article match the repository files linked above. The iterative traversal, gain map, update order, and initialization are retained as supplied.
