---
title: "LeetCode 102: Binary Tree Level Order Traversal with a Queue"
cover: lc102-cover.png
source: article.md
---

The queue in a breadth-first traversal can contain nodes from two different depths at the same time. If you use its changing size to decide when a level ends, you can put children in the same output list as their parents.

LeetCode 102 is a useful problem for understanding how to keep those boundaries intact. Capture the queue size before processing a level, and you know exactly how many nodes belong to it.

## Understand the required output

Given the root of a binary tree, return a list of lists. Each inner list contains the values at one depth, ordered from left to right. Start at the root and finish at the deepest occupied level.

For the official example:

```text
        3
       / \
      9   20
         /  \
        15   7

Input:  [3, 9, 20, null, null, 15, 7]
Output: [[3], [9, 20], [15, 7]]
```

The empty tree returns an empty list. The problem is marked Medium, permits zero to 2,000 nodes, and allows values from -1,000 to 1,000. The values may repeat. The tree structure, rather than the value of a node, determines where it appears in the result.

## Why walking the tree once per depth wastes work

One straightforward approach is to calculate the height and then traverse the tree separately for each depth. For depth zero, collect the root. For depth one, revisit the root and collect its children. Continue until every level has been collected.

This works, provided the traversal visits left children before right children. The problem is that every pass walks through the upper part of the tree again.

In a chain of n nodes, collecting the deepest level requires visiting all n nodes. The previous pass visits n - 1, and so on. The total number of visits grows quadratically. A better approach should visit each node once and still know where its level ends.

## Use breadth-first search with a fixed level boundary

Breadth-first search (BFS) uses a first-in, first-out queue. Start by adding the root. Remove nodes from the front and add their children to the back, left child first.

The queue controls the order of visits. To group those visits by depth, we need a second piece of information: the number of nodes waiting at the beginning of the current level.

The implementation uses three structures:

- `queue` holds references to nodes that have been discovered but not processed.
- `level` collects the values from the current depth only.
- `res` stores finished levels in order.

At the start of each outer iteration, capture the current queue length. Process exactly that many nodes, append each value to `level`, and enqueue any existing children. Append the finished `level` to `res` before starting another iteration.

The newly added children must wait for the next outer iteration, even though they are already in the queue. In the complete tree with values 1 through 7, removing node 2 leaves the queue [3, 4, 5]. Node 3 is still at the current depth, while 4 and 5 are one level deeper.

## Walk through the queue

Use the tree from the official example. In the table, the left side of the queue is its front. A snapshot is taken once per level, before removing its first node.

| Operation | Snapshot | Queue after operation | Current level | Completed result |
|---|---:|---|---|---|
| Enqueue root | 1 | [3] | [] | [] |
| Remove 3, add 9 and 20 | 1 | [9, 20] | [3] | [] |
| Commit level | 1 | [9, 20] | [3] | [[3]] |
| Start next level | 2 | [9, 20] | [] | [[3]] |
| Remove 9 | 2 | [20] | [9] | [[3]] |
| Remove 20, add 15 and 7 | 2 | [15, 7] | [9, 20] | [[3]] |
| Commit level | 2 | [15, 7] | [9, 20] | [[3], [9, 20]] |
| Start next level | 2 | [15, 7] | [] | [[3], [9, 20]] |
| Remove 15 | 2 | [7] | [15] | [[3], [9, 20]] |
| Remove 7 | 2 | [] | [15, 7] | [[3], [9, 20]] |
| Commit level | 2 | [] | [15, 7] | [[3], [9, 20], [15, 7]] |

![Animated BFS flowchart showing the tree, fixed queue length, remaining nodes, growing current level and completed result.](assets/lc102-bfs-flow.gif)

*The fixed count keeps newly enqueued children out of the level currently being processed.*

After removing 20, the queue contains two nodes again. Should the current iteration process them? No. Its initial count was two, and both 9 and 20 have been processed. The values 15 and 7 belong to the next depth.

The empty queue after processing 7 does not skip the final output. The inner loop finishes, the final level is appended, and the next outer condition ends the traversal.

## Kotlin implementation

```kotlin
// 102. Binary Tree Level Order Traversal
// https://leetcode.com/problems/binary-tree-level-order-traversal/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Use BFS with a queue to traverse the binary tree level by level from left
//   to right. At each step, snapshot the current queue size to process all
//   nodes belonging to the current level, collect their values into a list,
//   and enqueue their non-null children for the next level.
//
// Complexity: O(n) time, O(n) space

/**
 * Definition for a binary tree node.
 * class TreeNode(var `val`: Int = 0) {
 *     var left: TreeNode? = null
 *     var right: TreeNode? = null
 * }
 */

class Solution {
    fun levelOrder(root: TreeNode?): List<List<Int>> {
        if (root == null) return emptyList()
        val res = mutableListOf<List<Int>>()
        val queue = ArrayDeque<TreeNode>()
        queue.addLast(root)
        while (queue.isNotEmpty()) {
            val size = queue.size
            val level = ArrayList<Int>(size)
            for (i in 0 until size) {
                val node = queue.removeFirst()
                level.add(node.`val`)
                node.left?.let { queue.addLast(it) }
                node.right?.let { queue.addLast(it) }
            }
            res.add(level)
        }
        return res
    }
}
```

Notice how `val size = queue.size` sits outside the inner loop. The range `0 until size` contains exactly that many indices. Adding children cannot change the range.

`ArrayDeque<TreeNode>` uses `removeFirst()` and `addLast()` for efficient queue operations. `ArrayList<Int>(size)` reserves enough initial capacity for the current level, but its logical length starts at zero. Each call to `level.add` inserts one value.

The backticks around `val` are necessary because `val` is a Kotlin keyword. The null check at the beginning handles an empty tree, and the safe calls with `let` ensure that only existing children enter the queue.

## Python implementation

```python
# 102. Binary Tree Level Order Traversal
# https://leetcode.com/problems/binary-tree-level-order-traversal/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Use BFS with a queue to traverse the binary tree level by level from left
#   to right. At each step, snapshot the current queue size to process all
#   nodes belonging to the current level, collect their values into a list,
#   and enqueue their non-null children for the next level.
#
# Complexity: O(n) time, O(n) space

# Definition for a binary tree node.
# class TreeNode:
#     def __init__(self, val=0, left=None, right=None):
#         self.val = val
#         self.left = left
#         self.right = right

from collections import deque

class Solution:
    def levelOrder(self, root: Optional[TreeNode]) -> List[List[int]]:
        if not root:
            return []
        res = []
        queue = deque([root])
        while queue:
            level = []
            for _ in range(len(queue)):
                node = queue.popleft()
                level.append(node.val)
                if node.left:
                    queue.append(node.left)
                if node.right:
                    queue.append(node.right)
            res.append(level)
        return res
```

Python evaluates `range(len(queue))` once when entering the loop. It therefore captures the same level boundary as the explicit `size` in Kotlin. The deque may change inside the loop, but the range does not.

Use `deque.popleft()` to remove from the front. A regular Python list with `pop(0)` shifts the remaining elements and can make the traversal quadratic on wide trees.

Both solutions use the node type provided by LeetCode. The Python repository snippet also assumes that the judge provides the `Optional` and `List` typing names; import them from `typing` when using the snippet in a standalone script.

## Why the algorithm is correct

The invariant at the start of each outer iteration is that the queue contains exactly the nodes at the current depth in left-to-right order.

Initially the queue holds just the root, which is the entire first level. The invariant holds.

Assume it holds for some depth d. The snapshot captures the number of nodes at that depth. Each removal consumes one of those nodes, because any children added during that iteration go to the back, behind all unprocessed nodes of depth d.

The nodes are removed in their existing left-to-right order. Their children are inserted in parent order, with each left child preceding its right sibling. Consequently, after exactly the captured number of removals, `level` contains all values at depth d in order, and the queue holds exactly the nodes at depth d + 1 in order.

Appending `level` preserves the required ordering of the outer list and establishes the invariant for the next iteration.

In a tree, every non-root node has exactly one parent. It enters the queue once, is removed once, and cannot be reintroduced. With finitely many nodes, the queue eventually becomes empty. No occupied level is missed.

## Time and space complexity

Let n be the node count, h the number of occupied levels, and w the maximum number of nodes at any one level.

| Approach | Time | Auxiliary space |
|---|---|---|
| Traverse separately for each depth | O(nh), worst-case O(n²) | O(h) recursion stack |
| Queue with level-size snapshot | O(n) | O(w) queue |

With separate traversals, computing the height takes O(n) time and O(h) stack space. Each depth pass visits at most n nodes. For a chain, the sum of prefix lengths is n(n + 1)/2, so the quadratic worst case is attainable.

With BFS, each of the n nodes is inserted and removed once. Kotlin's deque insertions are amortized O(1) with occasional resizing, and front removal takes O(1). Python's deque supports O(1) operations at both ends. Each value joins one level list, and the aggregate list allocation and insertion work is O(n).

The queue can temporarily hold the unprocessed suffix of one level and the discovered prefix of the next. Its length is bounded by the sum of the widths of two consecutive levels, at most 2w. At the beginning of the widest level it holds w nodes, so its peak size is Θ(w) for a nonempty tree.

The returned nested lists store n values and h inner lists, requiring O(n) output space because h is at most n. The current level buffer becomes an output list without copying its elements. Including the result, space is O(n); excluding it, the queue needs O(w) auxiliary space. This explains the broader O(n) space bound in the repository comments.

## Edge cases worth testing

| Input | Expected output | What it checks |
|---|---|---|
| [] | [] | Empty tree |
| [1] | [[1]] | One level, no children |
| [1, null, 2, null, 3] | [[1], [2], [3]] | Right-only chain |
| [0, -2, -2, 5, null, null, 5] | [[0], [-2, -2], [5, 5]] | Repeated values, sparse levels |
| [1, 2, 3, 4, 5, 6, 7] | [[1], [2, 3], [4, 5, 6, 7]] | Wide level and child order |

A common mistake is to use a loop condition such as `i < queue.size` that reads the queue length after every removal and insertion. On the official example, it can consume 9 while still processing the root level because adding 9 and 20 increases the queue length. The opposite problem occurs when removing leaf nodes makes the queue shrink.

Capture the count once instead. In Python, the existing `range(len(queue))` already does this.

## When depth-first search is also a reasonable choice

Another O(n) solution uses depth-first search (DFS) with an explicit depth argument. Create a new result list when visiting a depth for the first time, append the current value to that depth's list, and visit left before right.

DFS uses O(h) recursive stack space, instead of the O(w) queue space used by BFS. On a wide, shallow tree, DFS can require less auxiliary memory. On a long chain, recursion can exhaust the language's call stack, particularly with the problem's 2,000-node limit in Python.

I prefer the iterative BFS solution for this particular output contract. It produces each level as a complete unit without recursion or depth indexing, which also makes it easy to adapt to returning the maximum value or the rightmost node on each level.

## References

- [LeetCode 102: Binary Tree Level Order Traversal](https://leetcode.com/problems/binary-tree-level-order-traversal/)
- [Kotlin solution](https://github.com/synchz/leetcode/blob/main/kotlin/0102-binary-tree-level-order-traversal.kt)
- [Python solution](https://github.com/synchz/leetcode/blob/main/python/0102-binary-tree-level-order-traversal.py)
