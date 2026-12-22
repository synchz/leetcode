---
title: "LeetCode 98: Validate a Binary Search Tree with Iterative Inorder Traversal"
cover: lc98-cover.png
source: article.md
---

Checking the immediate children of a node is not enough to validate a binary search tree. A descendant can satisfy its parent's ordering rule and still violate a constraint imposed by an ancestor.

LeetCode 98 is a useful exercise in turning that global constraint into a local comparison during traversal.

## The task

Given the root of a binary tree, return whether the entire tree satisfies the binary search tree (BST) property. Every value in a node's left subtree must be smaller than the node's value, and every value in its right subtree must be larger. Equality is invalid.

The [official problem](https://leetcode.com/problems/validate-binary-search-tree/) is Medium difficulty and belongs to Top Interview 150. There are 1 to 10,000 nodes, and each value can be any signed 32-bit integer, including both endpoints.

For example, `[2, 1, 3]` returns `true`. The input is a level-order representation of the tree, but the function receives a `TreeNode`, not an array.

## Why comparing children fails

Consider this example, represented by `[10, 5, 15, null, null, 6, 20]`:

```text
        10
       /  \
      5    15
          /  \
         6    20
```

Each immediate child is on the correct side of its parent. In particular, 6 is smaller than 15. However, 6 belongs to the right subtree of 10, where every value must be greater than 10. The answer is `false`.

One straightforward correct approach is to scan each node's entire left and right subtree, verify their values against the node, and repeat for every descendant. That works, but ancestors and descendants inspect overlapping sets of nodes.

A chain of n nodes can require roughly (n − 1) + (n − 2) + ... + 1 comparisons. We can avoid those repeated scans by choosing a traversal whose order already encodes the BST property.

## Derive the inorder approach

Inorder traversal visits the left subtree, then the current node, then the right subtree. In a valid BST, this produces a strictly increasing sequence.

For the example above, the full inorder sequence would be `5, 10, 6, 15, 20`. The first violation occurs when 6 follows 10. We can stop immediately without visiting 15 or 20.

There is no need to store the complete sequence. Keep only the last visited value and compare it with the next one.

The iterative version uses:

- A stack of nodes whose left paths are being explored and whose values have not yet been visited.
- A current traversal pointer, `node`, used to descend left or begin a right subtree.
- A nullable `prev`, which holds the last value accepted in inorder traversal.

Push nodes while following left links. Once there is no further left node, pop the stack and visit that node. If a previous value exists and the current value is less than or equal to it, return `false`. Otherwise, update `prev` and continue from the popped node's right child.

This repeats until the stack is empty and there is no subtree left to explore.

## Walk through the ancestor violation

The stack below is written from bottom to top. A node is visited only after it is popped; pushing a node does not validate its value yet.

| Operation | Stack after operation | Previous value | Next action |
| --- | --- | --- | --- |
| Push 10, descend to 5 | [10] | None | Push 5 |
| Push 5, reach null | [10, 5] | None | Pop 5 |
| Pop and accept 5 | [10] | 5 | Right child is null |
| Pop and accept 10 | [] | 10 | Move to 15 |
| Push 15, descend to 6 | [15] | 10 | Push 6 |
| Push 6, reach null | [15, 6] | 10 | Pop 6 |
| Pop 6, compare 6 <= 10 | [15] | 10 (unchanged) | Return false |

After accepting 10, the traversal enters the right subtree. The next value to visit is 6, not 15. Predict the comparison before the stack pops 6: is 6 strictly greater than 10?

It is not, so the algorithm returns `false` before updating `prev` or visiting the remaining nodes.

![Animated inorder stack and flowchart for the tree rooted at 10. The accepted values are 5 and 10, then 6 fails the strict increasing check.](assets/lc98-inorder-validation.gif)

*The stack retains 15 when 6 fails the comparison. Early termination avoids visiting the remaining values.*

## Kotlin implementation

The following implementation uses an explicit stack to avoid recursive calls, even on a deep tree. LeetCode supplies the `TreeNode` class.

```kotlin
// 98. Validate Binary Search Tree
// https://leetcode.com/problems/validate-binary-search-tree/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Run an iterative inorder traversal with a stack and remember the previously
//   visited value. In a valid BST inorder values are strictly increasing, so if
//   any value is not greater than the previous one, the tree is invalid.
//
// Complexity: O(n) time, O(h) space where h is the height of the tree

class Solution {
    fun isValidBST(root: TreeNode?): Boolean {
        val stack = ArrayDeque<TreeNode>()
        var node = root
        var prev: Int? = null
        while (stack.isNotEmpty() || node != null) {
            while (node != null) {
                stack.addLast(node)
                node = node.left
            }
            val cur = stack.removeLast()
            if (prev != null && cur.`val` <= prev) return false
            prev = cur.`val`
            node = cur.right
        }
        return true
    }
}
```

The inner loop pushes every node along a left path before the algorithm pops the next inorder node. `cur` refers to that popped node; the outer traversal pointer is updated to `cur.right` only after the comparison passes.

Notice the nullable `Int?` for `prev`. Using `Int.MIN_VALUE` as a sentinel would incorrectly reject a valid first node whose value is exactly that minimum. Kotlin's backticks around `val` access the LeetCode field named after a language keyword.

## Python implementation

```python
# 98. Validate Binary Search Tree
# https://leetcode.com/problems/validate-binary-search-tree/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Run an iterative inorder traversal with a stack and remember the previously
#   visited value. In a valid BST inorder values are strictly increasing, so if
#   any value is not greater than the previous one, the tree is invalid.
#
# Complexity: O(n) time, O(h) space where h is the height of the tree

class Solution:
    def isValidBST(self, root: Optional[TreeNode]) -> bool:
        stack = []
        node = root
        prev = None
        while stack or node:
            while node:
                stack.append(node)
                node = node.left
            node = stack.pop()
            if prev is not None and node.val <= prev:
                return False
            prev = node.val
            node = node.right
        return True
```

Python's list provides the stack through `append()` and `pop()`. Here `node` is reassigned to the popped node, so it serves the role of Kotlin's `cur` during the comparison.

Use `prev is not None` rather than `if prev`. Zero is a valid previous value, and a truthiness check would skip the comparison after visiting zero. The judge provides `TreeNode` and the usual typing context for `Optional`.

Both versions use the same order: pop, compare, update the previous value only on success, then move right.

## Why the algorithm is correct

There are two parts to the reasoning.

First, every valid BST has a strictly increasing inorder traversal. For each node, its entire left subtree contains smaller values and its right subtree contains larger values. Applying the same property recursively to those subtrees gives increasing sequences that join in increasing order around the node.

Conversely, suppose a binary tree has a strictly increasing inorder traversal. All nodes in a node's left subtree occur earlier in that sequence, so their values are smaller than its value. Every right subtree node occurs later and must be larger. This reasoning holds for each node, so the tree is a valid BST.

The loop maintains an invariant: before each new value is checked, all previously accepted inorder values form a strictly increasing prefix, and `prev` contains its final value if the prefix is nonempty.

A new value greater than `prev` preserves the invariant. A value less than or equal to `prev` breaks it and establishes that the tree is invalid. Strict comparisons also rule out duplicates, even when the duplicate nodes are separated by multiple levels.

Each node is pushed and popped at most once. Therefore, traversal either terminates early with a violation or exhausts the finite tree. If the loop finishes, the entire inorder sequence is strictly increasing, which establishes the BST property.

## Time and space complexity

Let n be the number of nodes and h be the height measured in nodes along the longest root-to-leaf path.

| Approach | Worst-case time | Auxiliary space |
| --- | --- | --- |
| Rescan each subtree (recursive) | O(n²) | O(h) |
| Materialize inorder values, then check | O(n) | O(n) |
| Iterative inorder with previous value | O(n) | O(h) |
| Recursive DFS with ancestor bounds | O(n) | O(h) |

Rescanning costs O(n²) on a chain because a succession of ancestors revisits almost the same subtree. A recursive implementation that retains no copied lists needs O(h) call stack space. Materializing all inorder values stores n values plus traversal state, even if a violation occurs early in the sequence.

For the implemented approach, the total number of pushes and pops is at most 2n. Kotlin's `ArrayDeque` and Python's list provide amortized O(1) operations at the end, with occasional backing storage growth. Each comparison and pointer update takes constant time. That gives O(n) worst-case time overall, with early exit on the first failed comparison.

The explicit stack contains at most h nodes at once. A balanced tree therefore needs O(log n) auxiliary space. An entirely left-skewed tree can need O(n) stack space; a right-skewed tree needs only a constant number of stack entries. The Boolean return value uses O(1) output space. No copy of the tree or complete traversal sequence is needed.

## Edge cases worth testing

The examples use level-order notation unless a shape is stated explicitly.

| Input | Expected | What it checks |
| --- | --- | --- |
| [2, 1, 3] | true | Ordinary valid BST |
| [5, 1, 4, null, null, 3, 6] | false | Invalid right child |
| [10, 5, 15, null, null, 6, 20] | false | Ancestor violation |
| [2, 2, 3] | false | Equality is rejected |
| [0, null, 0] | false | Previous value zero is not absent |
| [-2147483648] | true | Minimum integer as the first value |
| [2147483647, -2147483648] | true | Both signed integer endpoints |
| 10,000 nodes in a descending left chain | true | Maximum-depth valid input |
| 10,000 nodes in an ascending right chain | true | Deep traversal without recursion |

A null root is outside the official input range, but both implementations naturally return `true` for an empty tree.

The common mistake is using `<` instead of `<=` to detect a violation. That accepts duplicates even though the problem explicitly requires strict ordering.

## When ancestor bounds are a better fit

Another linear-time solution passes an exclusive lower bound and upper bound into every subtree. The left child inherits the lower bound and receives its parent's value as the upper bound. The right child receives its parent's value as the lower bound and inherits the upper bound.

This has the advantage of rejecting a value as soon as it violates any ancestor constraint, even before exploring its left subtree. Bounds must represent absence without excluding valid integer endpoints: nullable bounds or sufficiently wide integer sentinels work in Kotlin.

For this problem, iterative inorder is a good default when the interview asks for a Boolean and tree depth may reach 10,000 nodes. It stores one earlier value and avoids recursive call-stack limits. Use explicit bounds when locating an invalid node and explaining which ancestor constraint was violated matters to the caller.

## References

- [LeetCode 98: Validate Binary Search Tree](https://leetcode.com/problems/validate-binary-search-tree/)
- [Kotlin solution](https://github.com/synchz/leetcode/blob/main/kotlin/0098-validate-binary-search-tree.kt)
- [Python solution](https://github.com/synchz/leetcode/blob/main/python/0098-validate-binary-search-tree.py)
