---
title: "LeetCode 230: Kth Smallest Element in a BST With an Inorder Stack"
cover: lc230-cover.png
source: article.md
---

If you need the third smallest value in a binary search tree (BST), visiting every node can be unnecessary. The tree already gives you an ordering guarantee. The problem is to use that guarantee without losing track of the ancestors you still need to visit.

LeetCode 230 is a Medium problem from Top Interview 150. It is a useful exercise in recognizing when an ordered traversal can stop early, rather than building an entire intermediate collection.

## What the problem asks

Given the root of a BST and a rank `k`, return the value at that rank when the node values are arranged in increasing order. Ranks start at one, so `k = 1` means the minimum value.

For example, the official input `root = [3,1,4,null,2]`, with `k = 1`, returns `1`.

The [original problem](https://leetcode.com/problems/kth-smallest-element-in-a-bst/) guarantees:

- The tree contains `n` nodes, where `1 <= k <= n <= 10^4`.
- Node values range from `0` through `10^4`.

The important constraint is that the input is a BST. Every value in the left subtree of a node is smaller than the node's value, and every value in the right subtree is greater. The tree need not be balanced.

## Start with the ordering guarantee

One straightforward approach is to visit all nodes, collect their values, sort the collection, and return the value at index `k - 1`.

That works even for an ordinary binary tree. But sorting does work that the BST has already made unnecessary. A traversal in the order left subtree, current node, right subtree produces the values in increasing order.

A better baseline is therefore to perform an inorder traversal and collect the values in a list. This takes linear time without sorting, but it still visits every node and stores every value before indexing the list.

For this problem, I prefer an iterative traversal with an early return. We only need one value, and there is no requirement to build the sorted list. Once the traversal visits its kth node, the remaining nodes cannot change the answer.

## What the stack represents

A recursive inorder traversal would descend into the left subtree before processing the current node. The call stack would remember the ancestors that need to be processed after that subtree finishes.

We can represent that pending work explicitly with a stack.

- `node` points to the subtree whose left path we still need to explore.
- `stack` stores nodes that have been discovered but have not yet been visited in inorder.
- The remaining rank, `left` in Kotlin or `k` in Python, tracks how many visits are still needed.

Push the current node and move to its left child until there is no further left child. Pop the top node. This is the next node in ascending order, so decrement the remaining rank.

If the remaining rank is zero, return the popped node's value immediately. Otherwise, move to that node's right child and repeat. The right subtree may contain smaller values than an ancestor still on the stack, which is why we must explore it before popping that ancestor.

The outer loop continues while either a subtree remains to be explored or the stack contains pending nodes.

## Walk through the official second example

Use `root = [5,3,6,2,4,null,null,1]` and `k = 3`.

```text
        5
       / \
      3   6
     / \
    2   4
   /
  1
```

The full inorder sequence would be `[1, 2, 3, 4, 5, 6]`. We use it here as a reference for the dry run, not as a collection that the algorithm builds.

The trace below uses Kotlin's name `left` for the remaining rank. The rightmost entry in each stack is the top. A pop is the actual inorder visit.

| Operation | Stack after operation | Remaining rank | Next action |
|---|---|---:|---|
| Start at 5 | [] | 3 | Explore the left path |
| Push 5 | [5] | 3 | Move to 3 |
| Push 3 | [5, 3] | 3 | Move to 2 |
| Push 2 | [5, 3, 2] | 3 | Move to 1 |
| Push 1 | [5, 3, 2, 1] | 3 | Left child is null |
| Pop 1 | [5, 3, 2] | 2 | Right child is null |
| Pop 2 | [5, 3] | 1 | Right child is null |
| Pop 3 | [5] | 0 | Return 3 |

After pushing 1, there are four nodes in the stack, yet no node has been counted. Which node gets counted first? It is 1, because its left subtree is empty and it is at the top of the stack.

![Animated flowchart tracing the left descent, stack pops, remaining rank and return of 3.](assets/lc230-inorder-flow.gif)

*The algorithm stops on the third pop. Nodes 4 and 6 are never pushed, and node 5 remains pending.*

Notice that the stack is not a sorted output list. It holds the work that we have deferred. Pushing 5 does not mean that 5 is the smallest value. We count it only once its left subtree has been visited.

## Kotlin solution

```kotlin
// 230. Kth Smallest Element in a BST
// https://leetcode.com/problems/kth-smallest-element-in-a-bst/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Run an iterative inorder traversal of the BST with a stack. Inorder visits
//   values in ascending order, so the k-th node popped from the stack is the
//   k-th smallest value. Stop as soon as k nodes have been popped.
//
// Complexity: O(n) time, O(h) space where h is the height of the tree

class Solution {
    fun kthSmallest(root: TreeNode?, k: Int): Int {
        val stack = ArrayDeque<TreeNode>()
        var node = root
        var left = k
        while (stack.isNotEmpty() || node != null) {
            while (node != null) {
                stack.addLast(node)
                node = node.left
            }
            val cur = stack.removeLast()
            left--
            if (left == 0) return cur.`val`
            node = cur.right
        }
        return -1
    }
}
```

`ArrayDeque<TreeNode>()` stores the pending node references. The implementation uses the same end of the deque for `addLast` and `removeLast`, giving it last-in, first-out behavior.

The parameter `k` is immutable in Kotlin, so the implementation copies it to `left`. It decrements that counter after popping a node, not during the descent. The property named `val` needs backticks in Kotlin because `val` is a keyword.

The final `return -1` is a fallback if traversal is exhausted without finding the requested rank. Valid problem inputs cannot reach it.

[Kotlin implementation on GitHub](https://github.com/synchz/leetcode/blob/main/kotlin/0230-kth-smallest-element-in-a-bst.kt)

## Python solution

```python
# 230. Kth Smallest Element in a BST
# https://leetcode.com/problems/kth-smallest-element-in-a-bst/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Run an iterative inorder traversal of the BST with a stack. Inorder visits
#   values in ascending order, so the k-th node popped from the stack is the
#   k-th smallest value. Stop as soon as k nodes have been popped.
#
# Complexity: O(n) time, O(h) space where h is the height of the tree

class Solution:
    def kthSmallest(self, root: Optional[TreeNode], k: int) -> int:
        stack = []
        node = root
        while stack or node:
            while node:
                stack.append(node)
                node = node.left
            node = stack.pop()
            k -= 1
            if k == 0:
                return node.val
            node = node.right
        return -1
```

Python uses the end of a list as a stack. `append()` pushes a node and `pop()` removes the most recently appended node. Both are amortized constant-time operations when used at that end.

This implementation reuses the name `node` for the popped node and decrements the local parameter `k`. That does not modify any tree node or the caller's integer. The traversal order and stopping condition are the same as in Kotlin.

Both listings use the `TreeNode` definition provided by LeetCode; Python also relies on the platform-provided `Optional` type name.

[Python implementation on GitHub](https://github.com/synchz/leetcode/blob/main/python/0230-kth-smallest-element-in-a-bst.py)

## Why the kth pop is correct

Consider the moment immediately before a pop, after the inner loop has exhausted the current left path.

All nodes popped in earlier iterations form an initial segment of the inorder traversal. The stack contains the ancestors and other pending nodes required to resume it. The node at the top has no unprocessed left subtree, so it is the next node in inorder.

This holds initially because the first left descent reaches the minimum node. After a pop, moving to its right child and descending left prepares the smallest value in that right subtree, if it exists. When the right subtree is empty, the next pending ancestor is already on the stack. This preserves the traversal order at the next pop.

Inorder visits a BST in ascending value order. After exactly `i` pops, the traversal has therefore visited the `i` smallest values and the remaining rank is the original `k - i`.

When that counter becomes zero, exactly `k` nodes have been visited. The last popped value is the kth smallest.

Each node can be pushed and popped at most once. The tree is finite, and the valid-rank guarantee means the traversal must reach the kth pop before it runs out of nodes.

## Derive the costs

Let `n` be the total node count, `h` the tree height measured in nodes on the longest root-to-leaf path, and `k` the requested rank.

| Approach | Time | Auxiliary space |
|---|---|---|
| Collect all values and comparison sort | O(n log n) worst case | O(n), including the value list |
| Collect full inorder sequence | O(n) | O(n), including the list |
| Iterative inorder with early return | O(h + k), O(n) worst case | O(h) |

The repository comments give the conservative `O(n)` time bound. We can be more precise for the early-return implementation.

Exactly `k` nodes are popped. Each push either corresponds to a node that will be popped before returning or a node still pending at the end. At most `h` pending nodes can remain, so there are at most `k + h` pushes. There can never be more than `n` pushes in total.

With amortized constant-time stack operations, the time bound is `O(min(n, h + k))`, commonly expressed as `O(h + k)` with an `O(n)` worst case. The stack holds at most `h` references. Returning an integer needs constant output space.

On a balanced BST, `h = O(log n)`, so the bound becomes `O(log n + k)`. For a left-skewed tree, we might need to push all `n` nodes before the first pop, even if `k = 1`. Early termination does not guarantee logarithmic time.

## Edge cases that matter

| Tree in level order | k | Expected | What it checks |
|---|---:|---:|---|
| [0] | 1 | 0 | Single node, minimum allowed value |
| [3,1,4,null,2] | 1 | 1 | Stop at the minimum |
| [3,1,4,null,2] | 2 | 2 | Explore a popped node's right subtree |
| [3,1,4,null,2] | 4 | 4 | Stop at the maximum |
| [4,3,null,2,null,1] | 1 | 1 | Full left descent before the first pop |
| [1,null,2,null,3,null,4] | 4 | 4 | Right-skewed tree |

Two errors are particularly easy to make. Decrementing the rank when pushing a node counts discovery order, not sorted order. And setting the current node to its right child before saving or reading the popped value can lose the answer or dereference null.

A recursive traversal can be written with the same early stopping rule, provided the return condition propagates through the callers. An explicit stack keeps that condition local to one loop and avoids dependence on the recursion depth limit.

## Follow-up: when the tree changes frequently

The original problem also asks how to optimize repeated rank queries when nodes are inserted and deleted.

For a single query, the inorder stack avoids extra metadata. If queries are frequent, augment each node with the size of its subtree. At a given node, let `L` be the number of nodes in its left subtree.

- If `k <= L`, continue in the left subtree.
- If `k == L + 1`, return the current value.
- Otherwise, subtract `L + 1` from `k` and continue in the right subtree.

This turns rank selection into a single root-to-leaf descent, costing `O(h)` time and `O(1)` auxiliary space for an iterative query. The size field must be maintained after every insertion and deletion, including any tree rotations. That is `O(h)` update work along the affected path with constant additional metadata per node.

A balanced order-statistic tree gives logarithmic query and update time. An unbalanced BST can still require linear time. The trade-off is maintenance of subtree counts in exchange for faster repeated selection, rather than storing every inorder value on each query.

## References

- [LeetCode 230: Kth Smallest Element in a BST](https://leetcode.com/problems/kth-smallest-element-in-a-bst/)
- [Kotlin source](https://github.com/synchz/leetcode/blob/main/kotlin/0230-kth-smallest-element-in-a-bst.kt)
- [Python source](https://github.com/synchz/leetcode/blob/main/python/0230-kth-smallest-element-in-a-bst.py)
