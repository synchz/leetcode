---
title: "Binary Tree Zigzag Level Order Traversal: Keep the Queue Order Fixed"
cover: lc103-cover.png
source: article.md
---

LeetCode 103 | Medium | Top Interview 150

In a zigzag traversal, the direction changes after every level. That does not mean the order in which we add children to the BFS queue needs to change.

A regular breadth-first search already gives us the correct groups of nodes. We can collect each group in normal order, reverse the values on alternate levels, and leave the traversal itself alone. The distinction matters when a tree has missing children or an uneven shape.

## What the problem asks for

Given the root of a binary tree, return a nested list containing the values at each depth. Start at the root in left-to-right order, read the next level in right-to-left order, and keep alternating.

Consider the first example from [LeetCode 103](https://leetcode.com/problems/binary-tree-zigzag-level-order-traversal/).

```text
Input: [3, 9, 20, null, null, 15, 7]

        3
       / \
      9   20
         /  \
        15   7

Output: [[3], [20, 9], [15, 7]]
```

Every node belongs to exactly one output level. The tree can contain zero to 2,000 nodes, and each value is between -100 and 100 inclusive. Values need not be unique. We care about the positions of nodes, not their numeric order.

## Deriving the solution from ordinary BFS

One straightforward method is to find the height of the tree, then traverse from the root for each depth, collecting that depth's nodes. Reverse alternate lists before storing them. This works, but it can repeatedly visit the upper part of the tree. On a chain of n nodes, collecting successive depths can take 1 + 2 + ... + n visits, or O(n²) time.

BFS avoids that repeated traversal. Keep a queue of nodes that have been discovered but not processed. When a new level starts, the queue contains exactly that level's nodes in left-to-right order.

The implementation needs four pieces of state:

- `queue`: pending nodes, with the next node at the front.
- `level`: values collected for the current depth.
- `leftToRight` in Kotlin (`left_to_right` in Python): whether the current output stays in its original order.
- `res`: the completed output levels.

Capture the queue size at the beginning of each level. Remove exactly that many nodes from the front, append their values to `level`, and enqueue their existing children, left child first.

Once the current level is complete, reverse `level` if the direction flag is false. Add it to `res` and flip the flag for the next iteration.

I prefer this version in an interview over alternating which end of the queue to remove from. It keeps the traversal invariant simple, and reversing a list once per alternate level does not change the overall linear time bound.

## Walk through the queue

The queue starts with `[3]` and `leftToRight = true`. The front of the queue is shown on the left.

![Animated BFS flowchart showing the queue, collected level, direction and result for the tree rooted at 3.](assets/lc103-zigzag-flow.gif)

*The queue always discovers children in normal left-to-right order. Only the completed output level is reversed.*

| Step | Operation | Queue after operation | Current level |
|---|---|---|---|
| 1 | Capture size = 1, remove 3 | [9, 20] | [3] |
| 2 | Commit level, flip direction | [9, 20] | [3] |
| 3 | Capture size = 2, remove 9 | [20] | [9] |
| 4 | Remove 20, append its children | [15, 7] | [9, 20] |
| 5 | Reverse and commit, flip direction | [15, 7] | [20, 9] |
| 6 | Capture size = 2, remove 15 | [7] | [15] |
| 7 | Remove 7 | [] | [15, 7] |
| 8 | Commit level, flip direction | [] | [15, 7] |

After removing 9, the queue contains 20. When we remove 20, its children are added as 15 followed by 7, even though this is a right-to-left output level.

Pause at that point and predict the next queue. It is `[15, 7]`, not `[7, 15]`. We reverse the values `[9, 20]` before saving them, without changing the pending children.

The third level therefore starts in the correct order. The final result is `[[3], [20, 9], [15, 7]]`.

## Kotlin implementation

LeetCode supplies the `TreeNode` class. The following is the implementation in the public repository.

```kotlin
// 103. Binary Tree Zigzag Level Order Traversal
// https://leetcode.com/problems/binary-tree-zigzag-level-order-traversal/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Run a BFS with a queue, level by level, and flip a direction flag after each
//   level. On right-to-left levels, reverse the collected values before adding the
//   level to the result.
//
// Complexity: O(n) time, O(n) space

class Solution {
    fun zigzagLevelOrder(root: TreeNode?): List<List<Int>> {
        if (root == null) return emptyList()
        val res = mutableListOf<List<Int>>()
        val queue = ArrayDeque<TreeNode>()
        queue.addLast(root)
        var leftToRight = true
        while (queue.isNotEmpty()) {
            val size = queue.size
            val level = ArrayList<Int>(size)
            for (i in 0 until size) {
                val node = queue.removeFirst()
                level.add(node.`val`)
                node.left?.let { queue.addLast(it) }
                node.right?.let { queue.addLast(it) }
            }
            if (!leftToRight) level.reverse()
            res.add(level)
            leftToRight = !leftToRight
        }
        return res
    }
}
```

`ArrayDeque<TreeNode>` provides efficient operations at both ends. Here we only need `addLast` and `removeFirst`.

`val size = queue.size` is important. The queue grows while processing children, so its current size cannot serve as the changing limit for this loop. `ArrayList<Int>(size)` reserves capacity for the current level, and `reverse()` modifies the collected list in place before it is added to `res`.

Each level gets a new list. Flipping the flag after `res.add(level)` means the next iteration uses the opposite direction without changing any previously stored values.

## Python implementation

The judge supplies `TreeNode` and the typing names `Optional` and `List`. In a standalone script, import those typing names and define a node class.

```python
# 103. Binary Tree Zigzag Level Order Traversal
# https://leetcode.com/problems/binary-tree-zigzag-level-order-traversal/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Run a BFS with a queue, level by level, and flip a direction flag after each
#   level. On right-to-left levels, reverse the collected values before adding the
#   level to the result.
#
# Complexity: O(n) time, O(n) space

from collections import deque

class Solution:
    def zigzagLevelOrder(self, root: Optional[TreeNode]) -> List[List[int]]:
        if not root:
            return []
        res = []
        queue = deque([root])
        left_to_right = True
        while queue:
            level = []
            for _ in range(len(queue)):
                node = queue.popleft()
                level.append(node.val)
                if node.left:
                    queue.append(node.left)
                if node.right:
                    queue.append(node.right)
            if not left_to_right:
                level.reverse()
            res.append(level)
            left_to_right = not left_to_right
        return res
```

Python's `deque.popleft()` removes the front element in O(1) time. A plain list with `pop(0)` is a poor substitute, as it shifts the remaining elements on each removal.

The expression `range(len(queue))` evaluates the length once for that loop, giving the same snapshot as Kotlin's `size`. The call to `level.reverse()` mutates the list and returns `None`; assigning its return value to `level` would lose the list.

## Why the algorithm is correct

At the start of every outer loop iteration, the queue contains exactly the nodes at the current depth, ordered from left to right. The direction flag is true on even depths (starting at depth zero) and false on odd depths.

Initially the queue contains only the root, so the invariant holds.

Assume it holds at a given depth. Removing exactly the captured number of nodes visits every node at that depth once. Since the queue is FIFO and children are appended left first, then right, all children are placed after the remaining current-level nodes and in their proper left-to-right order. After the loop, the queue therefore contains exactly the next depth in its normal order.

The collected values are already left to right. Keeping or reversing them according to the flag produces the required output for the current depth. Flipping the flag establishes the direction invariant for the next depth.

Every non-root node is discovered once through its parent, and each discovered node is removed once. The finite tree eventually leaves the queue empty. At that point all levels have been emitted in the required order.

## Time and space complexity

Let n be the total number of nodes, h the height measured in levels, and w the maximum number of nodes at any depth.

| Approach | Time | Auxiliary space |
|---|---|---|
| Repeated depth traversal | O(nh) upper bound, O(n²) worst case | O(h) recursive stack |
| BFS with alternate reversal | O(n) | O(w) |

The BFS performs n enqueues and n dequeues. Array-backed deque growth and list growth are amortized O(1) per insertion in Kotlin; Python deque append and removal at either end are O(1). Reversing a level with k values costs O(k). Each node appears in only one level, so the sum of all reversed level lengths is at most n. Total time remains O(n), with no sorting or repeated traversal.

During an iteration, the queue may contain remaining nodes from the current depth together with discovered nodes from the next depth. It holds at most 2w nodes, which is O(w). The current level also holds at most w values. The reversal is in place, with O(1) extra working space.

The returned nested lists contain n values and at most n level lists, so output storage is O(n). Including output, total space is O(n), matching the repository comments. Excluding it, the BFS uses O(w) auxiliary space, which can still be O(n) on a wide tree.

## Edge cases worth checking

| Input (level order) | Expected output | What it checks |
|---|---|---|
| [] | [] | Empty tree |
| [1] | [[1]] | Single level |
| [1, 2, null, 3] | [[1], [2], [3]] | Left-skewed tree |
| [1, null, 2, null, 3] | [[1], [2], [3]] | Right-skewed tree |
| [0, -1, -1] | [[0], [-1, -1]] | Duplicate and negative values |
| [1, 2, 3, 4, null, null, 5] | [[1], [3, 2], [4, 5]] | Missing children and direction reset |

A useful mistake to test is enqueuing right children first on a right-to-left level. That can reverse the order of the *next* level, particularly when multiple parents have children. Another is flipping the flag after every node rather than every depth.

## Interview follow-up: can we avoid the reversal?

Yes. If a level contains k nodes, allocate k output positions. For the i-th dequeued node, place its value at index i when moving left to right, or at index k - 1 - i otherwise. Continue enqueuing children in the same order.

That version avoids the second pass over alternate levels, but still takes O(n) time and O(w) auxiliary space. It trades reversal for indexed placement and initialization. A separate deque for level values can also append at either end, but converting it to the required list still costs O(k).

The practical choice is to keep the queue invariant clear. Use the simplest way to produce the required output order without making child discovery depend on that order.

## References

- [Official problem and constraints](https://leetcode.com/problems/binary-tree-zigzag-level-order-traversal/)
- [Kotlin solution](https://github.com/synchz/leetcode/blob/main/kotlin/0103-binary-tree-zigzag-level-order-traversal.kt)
- [Python solution](https://github.com/synchz/leetcode/blob/main/python/0103-binary-tree-zigzag-level-order-traversal.py)
