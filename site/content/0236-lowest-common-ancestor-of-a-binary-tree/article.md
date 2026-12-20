---
title: "LeetCode 236: Finding the Lowest Common Ancestor Using Parent Pointers"
cover: lc236-cover.png
source: article.md
---

A binary tree gives you a reference to each node's children, but it does not give you a way to move back to the parent. For the lowest common ancestor problem, that missing direction is useful. Once both target nodes have a known path to the root, the problem becomes a search for the first common node on those paths.

LeetCode 236 allows a tree with up to 100,000 nodes. A recursive solution is concise, but a heavily skewed tree can exhaust the call stack. An iterative approach avoids that risk at the cost of additional memory.

## What the problem asks

Given a binary tree and references to two different nodes, `p` and `q`, return the deepest node that lies on both of their paths to the root. A node counts as its own ancestor.

Consider the tree used in the official problem examples, with a different pair of targets for this walkthrough.

```text
          3
        /   \
       5     1
      / \   / \
     6   2 0   8
        / \
       7   4
```

The level-order representation is `[3,5,1,6,2,0,8,null,null,7,4]`. For `p = 7` and `q = 4`, the answer is the node with value `2`.

The node with value `5` is also a common ancestor, but `2` is deeper. Return the actual node reference, rather than its integer value.

This is a general binary tree, so there is no guarantee that smaller values appear on the left and larger values on the right. The official constraints guarantee:

- Between 2 and 100,000 nodes, with unique values from -10^9 to 10^9 inclusive.
- Both target nodes exist in the tree and are distinct.

## Start with the paths to the root

One way to solve the problem is to find a path from the root to each target separately. Compare both paths from the beginning until they diverge. The last matching node is the lowest common ancestor.

For the example, those paths are `[3,5,2,7]` and `[3,5,2,4]`. They share the prefix `[3,5,2]`, so the answer is `2`.

Two depth-first searches can each visit up to `n` nodes. This is already O(n) time, but it repeats the search for shared parts of the tree. Recursive backtracking with mutable paths needs O(h) auxiliary space, where `h` is the height. Copying a whole path at every recursive call would add unnecessary work.

Instead, visit the tree once as needed and remember each edge in the reverse direction. A breadth-first search (BFS) can record a child's parent as soon as the child is discovered. The search can stop once both targets are in the map. Every ancestor of either target must already have been discovered.

## Build the parent map

The iterative solution uses these structures:

- `parent`: a hash map from a node reference to its parent reference. The root maps to `null` (Python `None`).
- `queue`: a FIFO queue of discovered nodes whose children have not yet been processed.
- `ancestors`: a hash set containing `p` and every node on its path back to the root.

Start with the root in the map and the queue. Remove the first node, record its left child if present, then its right child. Add each discovered child to the queue. Repeat while either target is missing from `parent`.

A target does not have to be removed from the queue before we can use its recorded parent. We only need to discover it.

## Walk through the example

For `p = 7` and `q = 4`, the following table shows the queue after each BFS iteration. The front of the queue is on the left.

| Processed node | New parent entries (child : parent) | Queue |
|---|---|---|
| Initialization | 3 : null | [3] |
| 3 | 5 : 3, 1 : 3 | [5, 1] |
| 5 | 6 : 5, 2 : 5 | [1, 6, 2] |
| 1 | 0 : 1, 8 : 1 | [6, 2, 0, 8] |
| 6 | None | [2, 0, 8] |
| 2 | 7 : 2, 4 : 2 | [0, 8, 7, 4] |

Both targets have now been discovered. The queue still has four entries, but the next loop condition is false, so BFS stops.

Starting with `node = p`, add the current node to `ancestors` and follow the parent map. The insertion order is `7, 2, 5, 3`. The set is unordered; the order shown here is the traversal order.

Next, start at `q = 4`. The set does not contain `4`, so follow `parent[4]`. Before moving again, check whether the new node belongs to the set.

The new node is `2`, which is already in `ancestors`. This is the first shared ancestor encountered while climbing from `q`, so the function returns that node.

![Animated BFS flowchart showing the queue, parent entries, p ancestor set, and q climbing to the first shared ancestor, node 2.](assets/lc236-lca-flow.gif)

*BFS records parents until both targets are known. The ancestor set then lets the climb from node 4 stop at node 2.*

## Kotlin implementation

LeetCode supplies the `TreeNode` class. The solution works with node references and stores nullable parent references to represent the root's missing parent.

```kotlin
// 236. Lowest Common Ancestor of a Binary Tree
// https://leetcode.com/problems/lowest-common-ancestor-of-a-binary-tree/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   BFS from the root, recording each node's parent, until both p and q are seen.
//   Collect p and all its ancestors into a set, then walk up from q until reaching
//   a node in that set. Iterative, so deep skewed trees are fine.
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
    fun lowestCommonAncestor(root: TreeNode?, p: TreeNode?, q: TreeNode?): TreeNode? {
        if (root == null) return null
        val parent = HashMap<TreeNode, TreeNode?>()
        parent[root] = null
        val queue = ArrayDeque<TreeNode>()
        queue.add(root)
        while (p !in parent || q !in parent) {
            val node = queue.removeFirst()
            node.left?.let { parent[it] = node; queue.add(it) }
            node.right?.let { parent[it] = node; queue.add(it) }
        }

        val ancestors = HashSet<TreeNode>()
        var node = p
        while (node != null) {
            ancestors.add(node)
            node = parent[node]
        }
        node = q
        while (node !in ancestors) {
            node = parent[node]
        }
        return node
    }
}
```

## Python implementation

Python uses a `deque` for constant-time queue operations at both ends. The explicit import makes the repository solution self-contained apart from the judge-provided `TreeNode` class.

```python
from collections import deque

# 236. Lowest Common Ancestor of a Binary Tree
# https://leetcode.com/problems/lowest-common-ancestor-of-a-binary-tree/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   BFS from the root, recording each node's parent, until both p and q are seen.
#   Collect p and all its ancestors into a set, then walk up from q until reaching
#   a node in that set. Iterative, so deep skewed trees are fine.
#
# Complexity: O(n) time, O(n) space

# Definition for a binary tree node.
# class TreeNode:
#     def __init__(self, x):
#         self.val = x
#         self.left = None
#         self.right = None

class Solution:
    def lowestCommonAncestor(self, root: 'TreeNode', p: 'TreeNode', q: 'TreeNode') -> 'TreeNode':
        parent = {root: None}
        queue = deque([root])
        while p not in parent or q not in parent:
            node = queue.popleft()
            for child in (node.left, node.right):
                if child:
                    parent[child] = node
                    queue.append(child)

        ancestors = set()
        node = p
        while node:
            ancestors.add(node)
            node = parent[node]
        node = q
        while node not in ancestors:
            node = parent[node]
        return node
```

## Why the update order matters

In both versions, the parent map doubles as the record of discovered nodes. Record the parent before adding a child to the queue. If the target is that child, the next BFS condition can safely stop the search.

In Kotlin, `p !in parent` checks key membership. Checking `parent[p] == null` instead would be wrong when `p` is the root, because its parent is deliberately null. Python has the same distinction between `p in parent` and `parent.get(p)`.

The map and set use node objects as keys. With LeetCode's ordinary node classes, they distinguish objects by identity. The algorithm does not need to compare numeric values, even though this problem guarantees unique values.

The Kotlin signature permits nullable references, but the problem guarantees non-null targets in a nonempty tree. The queue removal without an empty check relies on that guarantee. Python relies on the same precondition when it calls `popleft()`.

## Why this returns the lowest common ancestor

There are two properties to establish.

First, whenever a node is added to `parent`, its parent is recorded correctly, and its entire ancestor chain is already recorded. This is true initially because the root has no parent. During BFS, each new child is reached from a node already present in the map, so recording the edge preserves the property.

A finite tree has a unique root-to-node path. Each non-root node is discovered once because it has exactly one parent. Since both targets exist, BFS eventually discovers them and terminates.

Second, after the first upward traversal, `ancestors` contains exactly the chain from `p` through the root. During the climb from `q`, each previously visited node has failed the membership test, so none is a common ancestor.

Moving to a parent decreases depth by one. The first membership match therefore has the greatest depth among all common ancestors. There must be a match because both chains include the root. The function returns that match, which also handles the case where a target is itself the lowest common ancestor.

## Time and space complexity

Let `n` be the number of nodes, `h` the height in edges and `w` the maximum number of nodes at any level.

BFS discovers at most `n` nodes and processes each discovered edge at most once. Standard hash map insertions and lookups take expected amortized O(1) time; queue operations are amortized O(1). The ancestor traversal and the climb from `q` each take at most `h + 1` steps.

The resulting worst-case traversal size is O(n), and the expected total time is O(n) under ordinary hash behavior. Pathological hashing can degrade individual map or set operations, so this is not an unconditional deterministic linear-time guarantee.

The map uses O(n) auxiliary space in the worst case, the queue O(w) and the set O(h + 1). Together that is O(n) auxiliary space. The returned node already exists, so output storage is O(1).

| Approach | Time | Auxiliary space |
|---|---|---|
| Two DFS path searches with backtracking | O(n) worst case | O(h + 1) |
| Iterative BFS with parent map and set | O(n) expected, worst-case tree coverage | O(n) |
| Recursive one-pass DFS | O(n) worst case | O(h + 1) |

The recursive one-pass DFS can return a target when it encounters one, return the current node when both child calls find a non-null candidate, or propagate the single candidate upward. That version can use less memory in a balanced tree. For a depth near 100,000, however, an iterative implementation is a reasonable choice because it does not consume one call frame per tree level.

## Edge cases worth testing

| Tree (level order) | p | q | Expected node |
|---|---:|---:|---:|
| [3,5,1,6,2,0,8,null,null,7,4] | 5 | 1 | 3 |
| [3,5,1,6,2,0,8,null,null,7,4] | 5 | 4 | 5 |
| [1,2] | 1 | 2 | 1 |
| [1,null,2,null,3] | 3 | 2 | 2 |
| [0,-2,9] | -2 | 9 | 0 |
| [3,5,1,6,2,0,8,null,null,7,4] | 7 | 4 | 2 |

A common mistake is to begin collecting ancestors at `parent[p]` instead of `p`. That omits `p` itself. For the official example with `p = 5` and `q = 4`, the incorrect set would contain only `3`, and the algorithm would return the root rather than `5`.

Similarly, searching according to node values as if the tree were a BST fails because the input is not ordered.

## What changes if there are many queries?

For one query, building a parent map and climbing the paths is enough. If the tree remains unchanged and thousands of queries arrive, rebuild nothing for each individual search. Store parent pointers and depths once and consider binary lifting: preprocess O(n log n) ancestor entries for O(log n) queries, rather than performing an O(h) climb for each query.

The decision depends on the number of queries, tree height and memory budget. For a single query on a potentially deep tree, I would keep the iterative parent-map implementation. It makes the stored state and termination condition easy to inspect.

## References and source code

- [LeetCode 236: Lowest Common Ancestor of a Binary Tree](https://leetcode.com/problems/lowest-common-ancestor-of-a-binary-tree/) (Medium, Top Interview 150)
- [Kotlin solution](https://github.com/synchz/leetcode/blob/main/kotlin/0236-lowest-common-ancestor-of-a-binary-tree.kt)
- [Python solution](https://github.com/synchz/leetcode/blob/main/python/0236-lowest-common-ancestor-of-a-binary-tree.py)
