---
title: "LeetCode 173: Binary Search Tree Iterator"
description: Build an inorder BST iterator with a left-spine stack, O(h) space, and amortized O(1) next operations.
cover: lc173-cover.png
source: article.md
---

A BST already stores its values in an order that an inorder traversal can expose. The iterator problem is about producing that order one value at a time without first copying every value into another collection.

The useful state is smaller than a traversal result. Keep only the nodes whose inorder visit is still pending along the active path. A stack represents that path, and each call to `next()` advances it just far enough to identify the next smallest value.

![LeetCode 173 cover: a binary search tree with the next inorder node highlighted and a compact stack holding the pending left path.](assets/lc173-cover.png)

## Understand the required iterator

[LeetCode 173. Binary Search Tree Iterator](https://leetcode.com/problems/binary-search-tree-iterator/) is a Medium problem in the Top Interview 150 list. Implement a class with three operations:

- `BSTIterator(root)` initializes an iterator over the supplied BST.
- `next()` advances the iterator and returns the next smallest value.
- `hasNext()` reports whether another value remains.

The first `next()` must return the smallest value in the tree. LeetCode guarantees that every `next()` call is valid, so the implementation does not need to define behavior for calling it after exhaustion.

The official example uses this tree:

```text
        7
       / \
      3   15
         /  \
        9    20
```

The input operation sequence is:

```text
["BSTIterator", "next", "next", "hasNext", "next",
 "hasNext", "next", "hasNext", "next", "hasNext"]
```

The corresponding output is:

```text
[null, 3, 7, true, 9, true, 15, true, 20, false]
```

The constraints allow up to 100,000 nodes, node values from 0 through 1,000,000, and up to 100,000 calls to `next()` and `hasNext()`. The follow-up asks for average O(1) operation time and O(h) memory, where `h` is the tree height. Those bounds rule out storing the complete traversal when the iterator can retain only a path through the tree. [Official statement](https://leetcode.com/problems/binary-search-tree-iterator/description/)

## The traversal order gives us the invariant

Inorder traversal visits a node in this order:

1. Visit its left subtree.
2. Visit the node itself.
3. Visit its right subtree.

For a binary search tree, every value in the left subtree is smaller than the node, and every value in the right subtree is larger. Therefore, inorder traversal produces the values in ascending order.

A recursive inorder traversal is easy to write, but an iterator cannot simply return the complete result from one method call. It needs to pause between values and preserve enough traversal state to resume later.

There are two obvious ways to preserve that state.

### Option 1: Materialize the traversal

Run a complete inorder traversal in the constructor and append every value to a list. Keep an integer cursor. `next()` reads the cursor position and increments it; `hasNext()` compares the cursor with the list size.

This gives O(1) time for each operation, but initialization visits all n nodes and the stored traversal consumes O(n) additional space. It also does work for values the caller may never request. If the caller reads only the first few values, most of that materialized list was unnecessary.

### Option 2: Preserve the active path

A recursive traversal pauses at each node while it explores the left subtree. The call stack implicitly stores the ancestors that still need to be visited. We can represent the same information explicitly with a stack.

For inorder traversal, the next node is always the leftmost node that has not yet been returned. Push the root and follow left children until there is no left child. The stack top is now the next value.

After returning a node, its left subtree and the node itself are finished. The only remaining region that can follow it is its right subtree. To prepare the next value, push the leftmost path of that right subtree.

That is the entire iterator state transition.

## What the stack stores

The stack contains node references, not copied values. Its top is the next node that inorder traversal would visit. Nodes below the top are ancestors whose own visit must wait until the current left-side work is complete.

The invariant is:

> The stack contains the pending nodes on the current inorder path, with the next node to return at the top. Every node already returned is absent from the stack, and every node not yet visited is either on the stack or inside the right subtree of a node on the stack.

The second part matters. A node does not have to be on the stack yet if it is still inside a right subtree that has not become active. When its ancestor is popped, `pushLeft` exposes that subtree's leftmost path.

### Initialization: push the root's left spine

For the example tree, start at 7:

- Push 7, then move to its left child 3.
- Push 3. It has no left child, so stop.

The stack, shown from bottom to top, is `[7, 3]`. The top value 3 is the smallest value in the tree, so the first `next()` call is ready without any additional search.

### `next()`: pop, then expose the right subtree

The operation has a strict order:

1. Pop the top node. It is the next inorder node.
2. Push the left spine beginning at that node's right child.
3. Return the popped node's value.

Why does the right subtree matter? Once the current node is returned, its left subtree and itself are complete. Its right subtree is the only part of its local inorder traversal that remains. Pushing that subtree's left spine puts its smallest node at the top of the stack.

Do not push the popped node's right child alone and stop. If that child has a left subtree, the leftmost descendant must be returned first.

### `hasNext()`: inspect the pending path

The stack is empty exactly when no unvisited node remains. No traversal is needed. Checking whether the stack is nonempty is O(1) time.

## Dry run: follow every stack change

Use the tree `[7, 3, 15, null, null, 9, 20]`. Stack entries below are written from bottom to top.

| Operation | Node popped | Right-subtree path pushed | Stack after operation | Result |
|---|---:|---|---|---:|
| Initialize | | Push 7, then 3 | `[7, 3]` | |
| `next()` | 3 | None | `[7]` | 3 |
| `next()` | 7 | Push 15, then 9 | `[15, 9]` | 7 |
| `hasNext()` | | No mutation | `[15, 9]` | `true` |
| `next()` | 9 | None | `[15]` | 9 |
| `hasNext()` | | No mutation | `[15]` | `true` |
| `next()` | 15 | Push 20 | `[20]` | 15 |
| `hasNext()` | | No mutation | `[20]` | `true` |
| `next()` | 20 | None | `[]` | 20 |
| `hasNext()` | | No mutation | `[]` | `false` |

The second call is the important transition. After popping 7, the algorithm enters its right subtree rooted at 15. It pushes 15 and then its left child 9. The stack top becomes 9, which is smaller than 15 and must be returned first.

The animation below follows the same operation order and example. The active node and stack are highlighted together so the stack contents can be checked against each decision.

![Animated flowchart: the iterator initializes the left spine, pops each next inorder node, pushes the left spine of its right subtree and finishes with an empty stack.](assets/lc173-operation-flow.gif)

*Each node is pushed when its path becomes active and popped exactly once. The right subtree is added only after its parent is returned.*

## Kotlin implementation

The repository implementation uses Kotlin's `ArrayDeque<TreeNode>`. `add` appends to the end, and `removeLast` removes the last element, so the end of the deque acts as the stack top.

```kotlin
// 173. Binary Search Tree Iterator
// https://leetcode.com/problems/binary-search-tree-iterator/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Keep a stack holding the path of left children that are still unvisited.
//   next() pops the top node, which is the smallest remaining value, then pushes
//   the left spine of its right subtree. hasNext() just checks the stack.
//
// Complexity: next() and hasNext() amortized O(1) time, O(h) space

/**
 * Example:
 * var ti = TreeNode(5)
 * var v = ti.`val`
 * Definition for a binary tree node.
 * class TreeNode(var `val`: Int) {
 *     var left: TreeNode? = null
 *     var right: TreeNode? = null
 * }
 */
class BSTIterator(root: TreeNode?) {
    private val stack = ArrayDeque<TreeNode>()

    init {
        pushLeft(root)
    }

    fun next(): Int {
        val node = stack.removeLast()
        pushLeft(node.right)
        return node.`val`
    }

    fun hasNext(): Boolean {
        return stack.isNotEmpty()
    }

    private fun pushLeft(start: TreeNode?) {
        var node = start
        while (node != null) {
            stack.add(node)
            node = node.left
        }
    }
}
```

`pushLeft` is the only helper because initialization and every right-subtree transition need exactly the same operation. It walks downward while storing each node before following its left child. When the loop ends, the leftmost node is at the top.

`next()` removes that top node before calling `pushLeft(node.right)`. This order is important: the popped node has already been selected as the next inorder result, while its right subtree becomes the newly pending region. The method then returns the node value.

Kotlin's nullable node references are handled at the boundary. `pushLeft` accepts a nullable start node, so a missing right child naturally performs zero pushes. `removeLast()` is safe under the problem guarantee that `next()` is called only when another value exists.

Source: [Kotlin implementation in synchz/leetcode](https://github.com/synchz/leetcode/blob/main/kotlin/0173-binary-search-tree-iterator.kt).

## Python implementation

Python uses a list as the stack. `append` pushes and `pop` removes the last element. The algorithm and state invariant are identical to the Kotlin version.

```python
# 173. Binary Search Tree Iterator
# https://leetcode.com/problems/binary-search-tree-iterator/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Keep a stack holding the path of left children that are still unvisited.
#   next() pops the top node, which is the smallest remaining value, then pushes
#   the left spine of its right subtree. hasNext() just checks the stack.
#
# Complexity: next() and hasNext() amortized O(1) time, O(h) space

# Definition for a binary tree node.
# class TreeNode:
#     def __init__(self, val=0, left=None, right=None):
#         self.val = val
#         self.left = left
#         self.right = right
class BSTIterator:

    def __init__(self, root: Optional[TreeNode]):
        self.stack = []
        self._push_left(root)

    def next(self) -> int:
        node = self.stack.pop()
        self._push_left(node.right)
        return node.val

    def hasNext(self) -> bool:
        return bool(self.stack)

    def _push_left(self, node):
        while node:
            self.stack.append(node)
            node = node.left
```

`bool(self.stack)` returns `False` for an empty list and `True` otherwise. It does not consume an element, so repeated `hasNext()` calls leave the iterator unchanged.

The helper `_push_left` has the same responsibility as the Kotlin helper. Python's `None` ends the loop, whether the initial root is absent or a popped node has no right child. The LeetCode input guarantees a nonempty tree, but the helper itself handles `None` without special-case code.

Source: [Python implementation in synchz/leetcode](https://github.com/synchz/leetcode/blob/main/python/0173-binary-search-tree-iterator.py).

## Why the algorithm is correct

The proof follows the stack invariant.

**Initialization.** `pushLeft(root)` pushes the root and every node reached by repeatedly taking a left child. The final top is the leftmost node. No node in the tree can be smaller, because every ancestor is greater than or equal to its left descendants and every right subtree is greater than its root. Thus the stack top is the first node in inorder order. The remaining ancestors are pending visits, and right subtrees remain reachable from those ancestors.

**Preservation after `next()`.** Assume the stack top is the smallest unreturned node. Popping it returns the correct next value. Its left subtree has already been processed, and the node itself is now complete. Its right subtree is the next region in inorder order. Pushing the left spine of that right subtree places its smallest node above the pending ancestors. If the right subtree is empty, no new node is pushed and the next pending ancestor remains on top. In either case, the invariant holds for the next call.

**Exhaustion.** Every unreturned node is either represented on the stack or belongs to a right subtree that will be exposed when its ancestor is popped. If the stack is empty, no such pending node remains. Conversely, if a node remains unreturned, the traversal path to it leaves a pending ancestor on the stack. Therefore, `hasNext()` returns `true` exactly when another inorder value exists.

By induction over calls to `next()`, every returned value is the next value in inorder order. Since inorder traversal of a BST is sorted, the iterator returns the BST values in ascending order.

## Complexity: distinguish one call from a complete traversal

Let:

- `n` be the number of nodes in the tree.
- `h` be the height of the tree, measured in nodes along the longest root-to-leaf path.

| Operation | Worst-case cost for one call | Amortized cost across a full traversal |
|---|---:|---:|
| Constructor | O(h) time | Not applicable |
| `next()` | O(h) time | O(1) time |
| `hasNext()` | O(1) time | O(1) time |
| Complete iteration | O(n) time | O(n) total |
| Auxiliary stack | O(h) space | O(h) space |

A single `next()` can be O(h) because `pushLeft` may descend an entire left spine. That does not happen for every call. Across a complete traversal, each node is pushed once and popped once. The total stack work is therefore O(n), spread across n calls to `next()`. The amortized cost per `next()` is O(1).

The stack holds at most one active path of pending nodes, so its maximum size is O(h). A balanced tree has height O(log n), while a completely skewed tree can have height O(n). The algorithm therefore uses O(log n) stack space for a balanced tree and O(n) in the worst-shaped tree.

The constructor also takes O(h), because it pushes only the initial left spine. It does not traverse nodes that are not needed to establish the first result.

## Edge cases and implementation mistakes

| Tree shape | Inorder output | What it checks |
|---|---|---|
| Single node `8` | `[8]` | One `next()` empties the stack. |
| Only left children `8 <- 5 <- 2` | `[2, 5, 8]` | Initialization stores the full left spine. |
| Only right children `2 -> 5 -> 8` | `[2, 5, 8]` | Each pop exposes the next right child. |
| Root with a right subtree that has a left child | `[3, 7, 9, 15, 20]` | `pushLeft` must descend beyond the immediate right child. |
| Empty root | `[]` | The helper leaves the stack empty; the platform problem itself supplies at least one node. |

The common mistake is pushing only `node.right` after a pop. On the example tree, popping 7 and pushing only 15 would make 15 the next result, skipping 9. Always push the entire left spine of the right subtree.

Another mistake is building a list of all values in the constructor and calling that O(h) space. A complete traversal list stores O(n) values, regardless of the tree height. The explicit stack is the part that meets the follow-up memory requirement.

A third mistake is describing every `next()` call as worst-case O(1). A call may push several nodes. The O(1) claim is amortized over the complete traversal, because no node is pushed or popped more than once.

## Interview follow-ups

**Can the iterator use Morris traversal and O(1) auxiliary space?** Morris inorder traversal temporarily changes tree pointers to create return paths. It can achieve O(1) auxiliary space, but it mutates the input tree during iteration and must restore every temporary link correctly. That is a poor default when the caller expects the tree to remain unchanged or another reader may access it concurrently. The explicit stack is easier to reason about and leaves the tree untouched.

**Can the iterator support reverse sorted order?** Yes. Reverse inorder visits right subtree, node, then left subtree. Initialize by pushing the right spine, then after popping a node push the right spine of its left subtree. The same amortized analysis applies.

**What if the tree changes while the iterator is active?** This implementation assumes the tree structure remains stable during iteration. Inserting or removing nodes can make the saved path inconsistent with the current tree. A production iterator would need a defined mutation policy, such as fail-fast version checks, snapshot semantics or externally synchronized access.

**What if callers can invoke `next()` after exhaustion?** The LeetCode contract rules that out. A reusable API could throw a clear exception when the stack is empty, or expose an optional result type. That behavior should be part of the API contract rather than relying on a deque or list implementation's incidental empty-pop exception.

## References and source attribution

- [LeetCode 173. Binary Search Tree Iterator](https://leetcode.com/problems/binary-search-tree-iterator/)
- [Kotlin source file](https://github.com/synchz/leetcode/blob/main/kotlin/0173-binary-search-tree-iterator.kt)
- [Python source file](https://github.com/synchz/leetcode/blob/main/python/0173-binary-search-tree-iterator.py)
- [Repository MIT License](https://github.com/synchz/leetcode/blob/main/LICENSE)

The Kotlin and Python implementations are reproduced from the public repository `synchz/leetcode`, licensed under the MIT License (Copyright (c) 2026 synchz). The algorithm explanation and worked trace are original explanatory material.
