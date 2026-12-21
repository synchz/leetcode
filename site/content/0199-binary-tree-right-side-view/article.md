---
title: "LeetCode 199: Binary Tree Right Side View using Level Order BFS"
cover: lc199-cover.png
source: article.md
---

Following right child pointers feels like a reasonable way to find the right side of a binary tree. It breaks as soon as the right subtree ends before the left subtree. A node from the left subtree may be the only visible node at a deeper level.

The useful decision is to select one node per depth. Breadth-first search (BFS) gives us the nodes at each depth in order. We can then keep the last node and move on without storing an entire level in a separate list.

## What the problem asks

[LeetCode 199. Binary Tree Right Side View](https://leetcode.com/problems/binary-tree-right-side-view/) is a Medium problem in the Top Interview 150 list. Given the root of a binary tree, return the value of the rightmost existing node at each depth, in increasing depth order.

The tree contains 0 to 100 nodes, and each node value is between -100 and 100 inclusive. Values need not be distinct. There is no ordering requirement on values.

Take the second example from the problem:

```text
Input:  [1, 2, 3, 4, null, null, null, 5]
Output: [1, 3, 4, 5]

        1
       / \
      2   3
     /
    4
   /
  5
```

At depth 1, node 3 is visible. At depth 2, node 4 is visible even though it belongs to the left subtree. At depth 3, node 5 is visible. We return values from the top of the tree down.

The array representation describes the tree in level order, with `null` marking missing children. The function itself receives a `TreeNode` reference rather than this array.

## Why following the right branch fails

Suppose we walk from the root to its right child whenever possible, falling back to its left child otherwise. In the example above, we visit 1 and 3. Node 3 has no children, so the walk ends and returns `[1, 3]`.

The error is that we have discarded node 2 and everything below it. The visibility rule is defined across an entire level, not within the children of a single node.

One straightforward correct approach is to traverse the tree level by level, store the values for every level, and then read the last value from each list. It takes O(n) time, but storing the complete traversal requires O(n) additional space.

BFS already visits the nodes of each level from left to right when we enqueue left children before right children. We can remove the separate level lists and collect the final value directly. The time complexity stays O(n), but the working storage now depends on how wide the tree gets.

## Capture the level size before processing children

A FIFO queue holds the nodes that still need to be processed. At the start, it contains only the root. For each level:

1. Save the current queue size as `levelSize` in Kotlin or `level_size` in Python.
2. Remove exactly that many nodes from the front, using a zero-based index `i`.
3. When `i == levelSize - 1` (or `i == level_size - 1`), append the current node's value to `result`.
4. Enqueue its non-null left child first, then its non-null right child. After all nodes of the current level have been processed, repeat with the next level.

The order of the last two operations follows the implementations below: record the value if the node is the last of its level, then enqueue its children.

The saved level size matters because the queue changes during the loop. Children of the next level arrive while nodes from the current level are still being processed. Using the live size as the loop boundary would mix the two levels.

## Walk through the queue

We start with `queue = [1]` and an empty `result`. The animation follows the actual operation order, including the test for the last index before the child enqueue operations.

![Animated BFS flowchart and queue trace for nodes 1, 2, 3, 4 and 5, selecting 1, 3, 4 and 5 at successive depths.](assets/lc199-bfs-flow.gif)

*The saved level size separates the current level from newly queued children. Only the last processed node at each depth contributes to the output.*

| Depth | Saved level size | Removed node (i) | Queue after children | Result after iteration |
| --- | ---: | --- | --- | --- |
| 0 | 1 | 1 (0) | [2, 3] | [1] |
| 1 | 2 | 2 (0) | [3, 4] | [1] |
| 1 | 2 | 3 (1) | [4] | [1, 3] |
| 2 | 1 | 4 (0) | [5] | [1, 3, 4] |
| 3 | 1 | 5 (0) | [] | [1, 3, 4, 5] |

The important transition happens when node 2 is removed. Its left child, 4, joins the queue behind node 3, so the queue becomes `[3, 4]`. Which node should contribute to the result for depth 1?

It is node 3. The saved level size is still 2 and the next index is 1. Node 4 is waiting for depth 2, even though it is already in the same queue.

After node 3 is removed, the following iteration of the outer loop takes a new snapshot of the queue size. That is how node 4 becomes visible at depth 2.

## Kotlin implementation

The implementation uses Kotlin's `ArrayDeque<TreeNode>` and returns a `List<Int>`. The `TreeNode` definition is supplied by LeetCode.

```kotlin
// 199. Binary Tree Right Side View
// https://leetcode.com/problems/binary-tree-right-side-view/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Use BFS with a queue to traverse the binary tree level by level from left
//   to right. For each level, process all nodes currently in the queue and
//   enqueue their non-null children. The last node processed at each level is
//   the rightmost visible node, so append its value to the result list.
//
// Complexity: O(n) time, O(w) space where w is the maximum width of the tree

/**
 * Definition for a binary tree node.
 * class TreeNode(var `val`: Int = 0) {
 *     var left: TreeNode? = null
 *     var right: TreeNode? = null
 * }
 */

class Solution {
    fun rightSideView(root: TreeNode?): List<Int> {
        if (root == null) return emptyList()
        val result = mutableListOf<Int>()
        val queue = ArrayDeque<TreeNode>()
        queue.addLast(root)
        while (queue.isNotEmpty()) {
            val levelSize = queue.size
            for (i in 0 until levelSize) {
                val node = queue.removeFirst()
                if (i == levelSize - 1) {
                    result.add(node.`val`)
                }
                node.left?.let { queue.addLast(it) }
                node.right?.let { queue.addLast(it) }
            }
        }
        return result
    }
}
```

`removeFirst()` gets the oldest pending node. `addLast()` places each child after the previously queued nodes. The safe call with `?.let` means missing children never enter the queue, and backticks around `val` allow access to the field whose name is a Kotlin keyword.

The range `0 until levelSize` excludes the upper bound. The last index is therefore `levelSize - 1`. Since the root is checked before queue initialization, every queued reference is non-null.

Source: [Kotlin solution in the repository](https://github.com/synchz/leetcode/blob/main/kotlin/0199-binary-tree-right-side-view.kt).

## Python implementation

The Python solution follows the same traversal with `collections.deque`. LeetCode supplies `TreeNode` and the typing names used in the method signature. To run the source outside that environment, provide the node class and import `Optional` and `List` from `typing`.

```python
# 199. Binary Tree Right Side View
# https://leetcode.com/problems/binary-tree-right-side-view/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Use BFS with a queue to traverse the binary tree level by level from left
#   to right. For each level, process all nodes currently in the queue and
#   enqueue their non-null children. The last node processed at each level is
#   the rightmost visible node, so append its value to the result list.
#
# Complexity: O(n) time, O(w) space where w is the maximum width of the tree

# Definition for a binary tree node.
# class TreeNode:
#     def __init__(self, val=0, left=None, right=None):
#         self.val = val
#         self.left = left
#         self.right = right

from collections import deque

class Solution:
    def rightSideView(self, root: Optional[TreeNode]) -> List[int]:
        if not root:
            return []
        result = []
        queue = deque([root])
        while queue:
            level_size = len(queue)
            for i in range(level_size):
                node = queue.popleft()
                if i == level_size - 1:
                    result.append(node.val)
                if node.left:
                    queue.append(node.left)
                if node.right:
                    queue.append(node.right)
        return result
```

Use `popleft()` instead of `list.pop(0)`. A Python list would have to shift its remaining elements on every removal from the front. On a wide tree, those shifts can make the traversal quadratic in the number of nodes.

The `range(level_size)` object fixes the number of iterations for the current depth, so enqueuing children does not extend that loop.

Source: [Python solution in the repository](https://github.com/synchz/leetcode/blob/main/python/0199-binary-tree-right-side-view.py).

## Why the last node is always correct

The invariant at the beginning of each outer iteration is that the queue contains exactly the existing nodes of one depth, ordered from left to right. The result already contains the rightmost node value from each earlier depth.

Initially, the queue contains only the root, so the invariant holds for depth 0. The result is empty.

Assume the invariant holds at depth d. We remove exactly the saved number of nodes. Because the queue is FIFO, the children added at the back cannot be removed before all the original nodes have been processed. Among those original nodes, the one removed at index `levelSize - 1` is the rightmost.

Every node of depth d + 1 is a child of exactly one node at depth d. By processing the parents in left-to-right order and adding their existing left child before their existing right child, we enqueue the next depth in left-to-right order. Omitting missing children does not change the relative order of the existing ones.

At the end of the inner loop, no nodes from depth d remain. The queue therefore contains exactly depth d + 1, or is empty. This preserves the invariant.

Each real node is added and removed once, and no null placeholders are queued. For a finite tree, the queue eventually becomes empty. We have then selected exactly one value per nonempty depth, in top-to-bottom order.

## Time and space complexity

Let n be the number of nodes, w the maximum number of existing nodes at any depth, and h the number of nonempty levels (zero for the empty tree).

| Approach | Time | Auxiliary space | Output space |
| --- | --- | --- | --- |
| BFS storing all levels | O(n) | O(n) | O(h) |
| BFS selecting the final node | O(n) | O(w) | O(h) |
| Right-first recursive DFS | O(n) | O(h) | O(h) |

Both BFS implementations perform one dequeue and at most two child enqueues per node. Kotlin's resizable deque has amortized O(1) additions and constant-time removal at the ends; Python's deque has approximately O(1) operations at both ends. Growing the result list also has amortized O(1) append cost. The total running time is O(n).

During a level transition, the queue may contain some nodes from the current depth and some from the next. It is bounded by the combined sizes of two adjacent levels, at most 2w, so the auxiliary space is O(w). The queue can reach w at a level boundary, giving a tight asymptotic bound for nonempty trees. The output stores h values and is counted separately. Including the output, total extra storage is O(w + h).

A balanced tree can have a final level containing about half its nodes, so w can be O(n). A chain has w = 1 and h = n: the queue stays constant in size, but the output still grows to n values.

## Edge cases and a common mistake

| Input (level order) | Expected | What it checks |
| --- | --- | --- |
| [] | [] | Empty tree |
| [0] | [0] | One node, including zero |
| [1, null, 3] | [1, 3] | Right child only |
| [1, 2, null, 4] | [1, 2, 4] | Left chain remains visible |
| [1, 2, 3, null, 5, null, 4] | [1, 3, 4] | Sparse children on both sides |
| [1, 2, 3, 4, null, null, null, 5] | [1, 3, 4, 5] | Left subtree extends deeper |
| [-100, 100, 100] | [-100, 100] | Duplicate and boundary values |

Do not use the largest value at a level. The rightmost node can have a smaller numerical value than any of its neighbors. Also avoid changing the enqueue order without changing which node gets selected: right-before-left traversal needs the first node of the level, not the last.

## When a depth-first approach makes sense

Another valid solution is a preorder DFS that visits the right child before the left child. The first time we reach a depth, we append the node's value, then continue exploring both subtrees.

The condition can be expressed as `depth == result.size` when depth starts at zero. The first visit at each depth is the rightmost node because the DFS explores every right subtree before the corresponding left subtree.

This still visits every node and takes O(n) time. Its recursive call stack uses O(h) auxiliary memory, which can be smaller than the BFS queue in a wide, shallow tree. A skewed tree reverses the comparison: DFS can need O(n) stack space while BFS uses O(1) queue space. The recursion depth is limited by the runtime stack, though the problem's 100-node bound is modest.

I prefer BFS for this problem when the explanation centers on levels. The level boundary is explicit, and adapting the solution for the left side view requires only selecting the first node rather than the last. If the input can be very wide and height is bounded, right-first DFS is worth considering.

The useful pattern is to process a fixed snapshot of a changing queue. It also applies to level-order traversal and any tree problem where a decision must be made once per depth.
