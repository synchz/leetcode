---
title: Count Complete Tree Nodes Without Visiting Every Node
cover: lc222-cover.png
source: article.md
---

LeetCode 222 asks us to count the nodes of a complete binary tree in less than O(n) time. A regular depth-first traversal can produce the right answer, but it still reads every node.

The useful constraint is that the tree is complete. We can calculate the size of one entire part of the tree at each step and continue into the other part.

## What the problem guarantees

Given the root of a complete binary tree, return its node count. All levels before the last are filled, and the last level has no gaps before its final node.

For example, `root = [1, 2, 3, 4, 5, 6]` contains six nodes. The final level has nodes 4, 5 and 6, but no node after 6.

The input may contain zero to 50,000 nodes, with values from 0 to 50,000. Values may repeat. We are counting nodes, not distinct values or the sum of their values.

A complete tree is not necessarily perfect. A perfect tree has every level filled, including its last level.

## Why counting every node is unnecessary

The straightforward recursive solution returns zero for an empty tree. For every other node, it adds one to the counts of the left and right children.

This takes O(n) time because each node is visited once. The recursion uses O(log n) auxiliary space for a complete tree. On an arbitrary skewed tree, that stack could instead grow to O(n).

There is nothing wrong with this approach for a general binary tree. Here, however, it ignores the completeness guarantee and fails the sublinear requirement.

Consider a perfect subtree with height h, where height counts the number of nodes on its leftmost path. Its levels contain 1, 2, 4 and so on, up to 2^(h - 1) nodes.

Their sum is 2^h - 1. An empty subtree has height zero, so the same formula gives zero.

Once we know that a subtree is perfect, reading its individual descendants is unnecessary.

## Identify which subtree is perfect

At the current node, measure the leftmost path of each child. Call the results `leftHeight` and `rightHeight` in Kotlin. Python uses `left_height` and `right_height`.

Because a complete tree fills its last level from the left, only two cases are possible:

- The heights are equal. The right subtree reaches the same deepest level as the left subtree, which means the left subtree must already be perfect. Count the left subtree and the current node, then move right.
- The left height is one greater than the right height. The right subtree does not reach the deepest level. Every level above that is filled, so the right subtree must be perfect at its shorter height. Count the right subtree and the current node, then move left.

For a perfect subtree with height h, adding its parent gives (2^h - 1) + 1 = 2^h. In code, this is `1 shl h` in Kotlin and `1 << h` in Python.

We do not need a stack, queue or recursion. The algorithm maintains a running `count` and one pointer, `node`, to the remaining subtree. The height helper uses a temporary pointer and counter.

## Walk through six nodes

Consider the official example `[1, 2, 3, 4, 5, 6]`.

```text
        1
      /   \
     2     3
    / \   /
   4   5 6
```

At node 1, the left spine of child 2 is 2, 4, so its height is 2. The left spine of child 3 is 3, 6, also height 2.

The heights match. The left subtree contains three nodes, and including node 1 gives four. Set `count = 4` and move to node 3.

At node 3, the left subtree has height 1 and the right subtree has height 0. Which side can we count without exploring it?

The right subtree is empty and therefore perfect for height zero. Adding the current node gives 2^0 = 1. Now `count = 5`, and we move to node 6.

Both child heights at node 6 are zero. The equal-height branch adds one, then moves to its missing right child. The loop ends with `count = 6`.

![Animated flowchart of left-spine comparisons and counted nodes for the six-node tree](assets/lc222-count-flow.gif)

*At each iteration, the highlighted branch counts the current node and a perfect child subtree. The remaining subtree becomes the next input.*

| Current node | Left height | Right height | Add | Count after | Next node |
|---|---:|---:|---:|---:|---|
| 1 | 2 | 2 | 4 | 4 | 3 |
| 3 | 1 | 0 | 1 | 5 | 6 |
| 6 | 0 | 0 | 1 | 6 | null |

Notice that node 6 appears in the height measurement at node 1, but it is not included in the first count. Measuring a spine tells us about tree shape. It does not count individual nodes.

## Kotlin implementation

The existing Kotlin solution uses a nullable pointer and an iterative height helper. LeetCode supplies the `TreeNode` definition.

```kotlin
// 222. Count Complete Tree Nodes
// https://leetcode.com/problems/count-complete-tree-nodes/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   At each node, measure the left spine height of its left and right subtrees.
//   If they match, the left subtree is perfect, so add it plus the node and move
//   right. Otherwise the right subtree is perfect one level shorter, so add it plus
//   the node and move left. Each step drops a level and costs O(log n) to measure.
//
// Complexity: O(log^2 n) time, O(1) space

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
class Solution {
    fun countNodes(root: TreeNode?): Int {
        var count = 0
        var node = root
        while (node != null) {
            val leftHeight = height(node.left)
            val rightHeight = height(node.right)
            if (leftHeight == rightHeight) {
                count += 1 shl leftHeight
                node = node.right
            } else {
                count += 1 shl rightHeight
                node = node.left
            }
        }
        return count
    }

    private fun height(start: TreeNode?): Int {
        var h = 0
        var node = start
        while (node != null) {
            h++
            node = node.left
        }
        return h
    }
}
```

The `while (node != null)` condition handles the empty tree without any special case before the loop.

The expression `1 shl leftHeight` computes an integer power of two. Under the 50,000-node limit, the largest possible child height is 15, so the shift and all additions fit in a Kotlin `Int`. For an unconstrained tree API, a wider numeric type or an explicit overflow check would be necessary.

The helper follows only `left` references. It never measures an entire subtree.

## Python implementation

The Python version makes the same decisions. LeetCode provides the node class and the typing context for `Optional`.

```python
# 222. Count Complete Tree Nodes
# https://leetcode.com/problems/count-complete-tree-nodes/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   At each node, measure the left spine height of its left and right subtrees.
#   If they match, the left subtree is perfect, so add it plus the node and move
#   right. Otherwise the right subtree is perfect one level shorter, so add it plus
#   the node and move left. Each step drops a level and costs O(log n) to measure.
#
# Complexity: O(log^2 n) time, O(1) space

# Definition for a binary tree node.
# class TreeNode:
#     def __init__(self, val=0, left=None, right=None):
#         self.val = val
#         self.left = left
#         self.right = right
class Solution:
    def countNodes(self, root: Optional[TreeNode]) -> int:
        count = 0
        node = root
        while node:
            left_height = self._height(node.left)
            right_height = self._height(node.right)
            if left_height == right_height:
                count += 1 << left_height
                node = node.right
            else:
                count += 1 << right_height
                node = node.left
        return count

    def _height(self, node):
        h = 0
        while node:
            h += 1
            node = node.left
        return h
```

Python's `<<` operator shifts the integer left, producing the same power of two. Python integers can grow beyond a fixed 32-bit range, although the constraints here do not require that flexibility.

Both implementations update the count before moving the pointer. Once the pointer moves to a child, the parent and the other child's subtree have already been accounted for.

## Why this returns the exact count

Use the following loop invariant: `count + size(node)` equals the total number of nodes in the original tree. Here, `size(null) = 0`.

Initially, `count = 0` and `node = root`, so the invariant holds.

Suppose it holds at the beginning of an iteration. The remaining subtree is itself complete because every subtree of a complete binary tree is complete.

If the child heights are equal, the left subtree is perfect. We add its exact size, plus one for the current node, and keep the right subtree as the remainder.

If the heights differ, the right subtree is perfect. We add that subtree's exact size plus one for the current node, and keep the left subtree instead.

In either case, the nodes we add are disjoint from the nodes still represented by `node`. Moving the pointer preserves the invariant.

Each iteration moves down one level, so eventually the pointer becomes null. The remaining size is then zero. The invariant becomes `count = size(root)`, which is the required answer.

This proof depends on completeness. For an arbitrary tree, equal child left-spine heights do not guarantee that either subtree is perfect.

## Time and space complexity

Let n be the number of nodes and H be the number of levels in the tree. For nonempty complete trees, H = floor(log2(n)) + 1.

The main loop runs at most H times. At each iteration, the two height measurements follow left spines whose lengths are at most the current remaining height minus one.

The work is bounded by a decreasing sum of heights: O(H + (H - 1) + ... + 1) = O(H^2). In the worst case, a perfect tree realizes that quadratic-in-height work because both spines are scanned at each level.

For nonempty trees, the worst-case time is O(log^2 n), which is sublinear in n. An empty tree takes O(1) time. Integer additions and shifts have constant cost within the given limits.

The algorithm uses a fixed number of pointers and integer counters. There is no recursion or collection, so auxiliary space is O(1).

| Approach | Time | Auxiliary space on complete trees |
|---|---|---|
| Recursive traversal | O(n) | O(log n) |
| Iterative perfect-subtree counting | O(log^2 n) | O(1) |

## Edge cases and a useful follow-up

| Level-order input | Expected count | Reason |
|---|---:|---|
| `[]` | 0 | Loop never starts |
| `[1]` | 1 | Both child heights are zero |
| `[1, 2]` | 2 | Right subtree is empty |
| `[1, 2, 3]` | 3 | Perfect tree |
| `[1, 2, 3, 4]` | 4 | Only the first slot of the last level is filled |
| `[1, 2, 3, 4, 5, 6]` | 6 | Both branches occur |
| `[0, 0, 0]` | 3 | Values do not affect the answer |
| Complete tree with 50,000 nodes | 50,000 | Upper input bound |

A common error is adding `2^h - 1` and then moving to the other subtree. That counts the perfect child but forgets the current node. In this algorithm the addition must be `2^h`.

Another interview follow-up is to count by binary-searching the occupied slots on the last level. Each existence check follows a path from the root in O(log n) time, and there are O(log n) checks. An iterative version also uses O(1) auxiliary space. Both methods exploit the same left-filled structure, but the perfect-subtree approach avoids maintaining index bounds for the last level.

If the completeness guarantee were removed, which step of the proof would fail first?

## Problem and implementations

- [LeetCode 222: Count Complete Tree Nodes](https://leetcode.com/problems/count-complete-tree-nodes/)
- [Kotlin solution](https://github.com/synchz/leetcode/blob/main/kotlin/0222-count-complete-tree-nodes.kt)
- [Python solution](https://github.com/synchz/leetcode/blob/main/python/0222-count-complete-tree-nodes.py)
