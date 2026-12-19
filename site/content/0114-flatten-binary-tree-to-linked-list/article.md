---
title: "LeetCode 114: Flatten Binary Tree to Linked List"
cover: cover.png
source: article.md
---

**Difficulty:** Medium  
**Study list:** Top Interview 150  
**Pattern:** In-place tree rewiring / preorder traversal  
**Problem:** [114. Flatten Binary Tree to Linked List](https://leetcode.com/problems/flatten-binary-tree-to-linked-list/)

A flattened tree is not a newly allocated linked list. It is the original tree nodes connected through their `right` pointers in preorder. That distinction is what makes the constant-space solution possible.

The implementation below walks down the evolving right edge. Whenever a node has a left subtree, it moves that subtree to the right and attaches the node's original right subtree after the rightmost node of the moved subtree.

The code is short. The important parts are the pointer-update order and why the repeated rightmost-node scans still have linear total cost.

![Cover: LeetCode 114, flatten a binary tree into a preorder right-pointer chain](assets/cover.png)

## The task

Given the root of a binary tree, modify the tree in place so that:

- Every node's `left` pointer is `null`.
- Every node's `right` pointer points to the next node.
- The resulting chain follows the original tree's preorder traversal: root, left subtree, right subtree.
- Reuse the existing nodes. Do not create replacement nodes for the output list.

For example:

```text
Input:
        1
       / \
      2   5
     / \   \
    3   4   6

Preorder: 1, 2, 3, 4, 5, 6

Output:
    1
     \
      2
       \
        3
         \
          4
           \
            5
             \
              6
```

The serialized LeetCode output is:

```text
[1, null, 2, null, 3, null, 4, null, 5, null, 6]
```

The constraints allow between 0 and 2,000 nodes, with values from -100 through 100. The follow-up asks for \(O(1)\) extra space. The values do not need to be sorted or unique; node identity and traversal order are what matter.

## Start from preorder, not from the linked-list shape

Preorder visits a node before either of its subtrees:

1. Visit the current node.
2. Visit its entire left subtree.
3. Visit its entire right subtree.

Suppose the current node is `1` in the example. Its left subtree must appear immediately after `1` in the flattened result. Its original right subtree, rooted at `5`, must appear after every node in the left subtree.

So the required order is:

```text
1 → [flattened left subtree] → [flattened original right subtree]
```

The question becomes: where can the original right subtree be attached so that it comes after the entire left subtree?

It belongs after the rightmost node of the left subtree. In this example, that node is `4`.

```text
Before:

        1
       / \
      2   5
     / \
    3   4

Rightmost node of left subtree: 4

Splice:

        1
       / \
      2   5
     / \
    3   4
         \
          5
```

Then move the left subtree to the right side of `1` and clear `1.left`.

```text
After the first splice:

    1
     \
      2
     / \
    3   4
         \
          5
           \
            6
```

The remaining left pointer at node `2` is handled when the traversal reaches `2`.

## The in-place algorithm

Maintain one pointer, `cur`, to the node currently being processed.

For each node:

1. If `cur.left` is `null`, there is no left subtree to move. Advance to `cur.right`.
2. Otherwise, start at `cur.left` and follow `right` pointers until reaching the rightmost node, `last`.
3. Attach the original right subtree to `last.right`.
4. Move the left subtree to `cur.right`.
5. Clear `cur.left`.
6. Advance to the new `cur.right`.

The order of steps 3 and 4 matters. Once `cur.right` is overwritten with `cur.left`, the original right subtree is no longer reachable from `cur`. Attach it to `last.right` first.

### Pointer update order

For a node with both children, the transformation is:

```text
last.right = cur.right   // preserve the original right subtree
cur.right = cur.left     // place the left subtree next in preorder
cur.left = null          // enforce the flattened-list shape
```

This is a pointer splice. No `TreeNode` is allocated, copied or deleted.

### Kotlin

File: [`kotlin/0114-flatten-binary-tree-to-linked-list.kt`](https://github.com/synchz/leetcode/blob/main/kotlin/0114-flatten-binary-tree-to-linked-list.kt)

```kotlin
class Solution {
    fun flatten(root: TreeNode?): Unit {
        var cur = root
        while (cur != null) {
            val left = cur.left
            if (left != null) {
                var last: TreeNode = left
                while (last.right != null) last = last.right!!
                last.right = cur.right
                cur.right = left
                cur.left = null
            }
            cur = cur.right
        }
    }
}
```

`left` captures the original left child before any rewiring. `last` walks only through right pointers inside that left subtree. The original right subtree is attached before `cur.right` is changed.

Kotlin's nullable types make the traversal conditions explicit. Inside the predecessor loop, `last.right!!` is safe because the loop has already established that `last.right != null`. The function returns `Unit`, matching LeetCode's in-place interface.

### Python

File: [`python/0114-flatten-binary-tree-to-linked-list.py`](https://github.com/synchz/leetcode/blob/main/python/0114-flatten-binary-tree-to-linked-list.py)

```python
class Solution:
    def flatten(self, root: Optional[TreeNode]) -> None:
        cur = root
        while cur:
            if cur.left:
                last = cur.left
                while last.right:
                    last = last.right
                last.right = cur.right
                cur.right = cur.left
                cur.left = None
            cur = cur.right
```

Python expresses the same pointer operations without explicit null comparisons. `None` is falsey, so `while cur`, `if cur.left` and `while last.right` all stop at the expected boundary.

Both implementations mutate the input nodes and return nothing.

## Walk through the example

Start with:

```text
        1
       / \
      2   5
     / \   \
    3   4   6
```

The original preorder is `1, 2, 3, 4, 5, 6`. The algorithm must preserve that order while removing every left edge.

### Step 1: Process node 1

`cur = 1`. Its left child is `2`, so search for the rightmost node in the left subtree.

- Start `last = 2`.
- `last.right` is `4`, so advance to `4`.
- `4.right` is `null`; stop.

Now attach the original right subtree:

```text
4.right = 5
```

Move the left subtree to the right and clear the left pointer:

```text
1.right = 2
1.left = null
```

The reachable structure is now:

```text
    1
     \
      2
     / \
    3   4
         \
          5
           \
            6
```

The original `5 → 6` chain is still reachable, but it now follows the rightmost node of the moved left subtree.

### Step 2: Process node 2

Advance `cur` to `1.right`, which is `2`.

Node `2` has a left child, `3`. It is already the rightmost node of its own left subtree:

```text
last = 3
last.right = 4
2.right = 3
2.left = null
```

The chain becomes:

```text
1 → 2 → 3 → 4 → 5 → 6
```

### Step 3: Process nodes 3, 4, 5 and 6

Each of these nodes has no left child. The loop simply advances through the right pointers.

No more rewiring is needed. When `cur` becomes `null`, every node has been processed.

<figure>
  <img src="assets/flatten-preorder-flow.gif" alt="Animated pointer-rewiring walkthrough: find the rightmost node of the left subtree, attach the original right subtree, move the left subtree right, and continue until preorder becomes a right-only chain." />
  <figcaption>Animated walkthrough of the six-node example. The predecessor splice preserves the original right subtree before moving the left subtree.</figcaption>
</figure>

Static fallback: [`assets/flatten-preorder-flow-fallback.png`](assets/flatten-preorder-flow-fallback.png).

## Why the algorithm is correct

The key invariant is:

> Before each iteration, every node already passed by `cur` is in its final preorder position, connected through right pointers, and has a null left pointer. The unprocessed portion remains reachable from `cur`.

Consider one iteration at node `cur`.

- If `cur.left` is null, preorder visits no left-subtree nodes before the original right subtree. Advancing to `cur.right` preserves the required order.
- If `cur.left` exists, preorder requires every node in that left subtree to appear before every node in the original right subtree.
- The rightmost node reached by following right pointers from `cur.left` is the final node on that subtree's current right boundary. Attaching the original right subtree there places it after the left subtree's right-side chain.
- Assigning `cur.right = cur.left` makes the left subtree the next portion of the preorder chain.
- Setting `cur.left = null` establishes the output condition for `cur`.

The algorithm then advances to the next node in the newly formed right chain. It never discards a subtree: the original right subtree is attached before the current right pointer is overwritten, and the left subtree remains reachable through the new right pointer.

By induction over the iterations, the processed prefix is always the correct preorder prefix. The loop ends only after the right chain is exhausted, so all nodes are included in preorder order and every left pointer is null.

## Complexity: why the nested loops are still linear

Let \(n\) be the number of nodes.

- **Time: \(O(n)\).** The outer pointer `cur` visits each node once. The inner predecessor scans also take only \(O(n)\) total across the entire run, not \(O(n)\) per outer iteration.
- **Auxiliary space: \(O(1)\).** The algorithm uses a fixed number of node references (`cur`, `left` and `last`). It does not allocate a stack, queue, list or recursive call frames.

The key is that the predecessor scans do not repeatedly walk the same right-edge path. A scan follows the right spine of one node's left subtree. If another scan starts inside that subtree, its starting node is either on that spine (so its own left subtree branches away from the scanned spine) or off that spine (so its subtree is disjoint from the scanned path). Therefore, the right-edge paths followed by separate predecessor scans do not overlap. Across the whole tree, the scans inspect at most a linear number of nodes/edges. Add the \(O(n)\) outer traversal and the total remains \(O(n)\).

This is a useful interview distinction: a nested loop does not automatically imply a quadratic bound. Count how often the inner loop can revisit the same structure. Here, the predecessor walks have a global linear bound.

| Approach | Time | Auxiliary space | Main trade-off |
|---|---:|---:|---|
| Preorder list + rebuild links | \(O(n)\) | \(O(n)\) | Simple, but stores node references |
| Iterative preorder stack | \(O(n)\) | \(O(h)\) to \(O(n)\) | Linear traversal, explicit stack |
| Reverse preorder recursion | \(O(n)\) | \(O(h)\) | Compact, but uses call stack |
| This predecessor splice | \(O(n)\) | \(O(1)\) | In-place and constant-space |

Here, \(h\) is the tree height. A skewed tree can have \(h = n\).

## Edge cases worth checking

| Input shape | Expected behavior |
|---|---|
| Empty tree | Return immediately; nothing changes |
| Single node | Keep the node; both children are already null |
| Only left children | Each left child moves to the right; the final chain follows the original root-to-leaf order |
| Only right children | No rewiring is required |
| Both children at several levels | Each original right subtree is appended after the right boundary of the moved left subtree |
| Negative or duplicate values | Values do not affect pointer operations; node order is still determined by structure |

The empty-tree case is handled by the loop condition. The single-node and right-only cases are handled by the `if cur.left` condition.

## Common mistakes

### 1. Replacing the right pointer before preserving it

This loses access to the original right subtree:

```kotlin
cur.right = cur.left
// The original cur.right is no longer reachable here.
```

Attach the original right subtree to `last.right` first.

### 2. Attaching the original right subtree to the left child

The correct attachment point is the rightmost node of the left subtree, not simply `cur.left`. Attaching it to the left child can overwrite that node's existing right subtree and break preorder.

### 3. Forgetting to clear the left pointer

Moving the left subtree to the right is not enough. The specification requires every node's left pointer to be null.

### 4. Advancing through the original right subtree too early

After rewiring, advance with `cur = cur.right`. This enters the moved left subtree first, which is exactly the next section of preorder.

### 5. Treating every nested loop as quadratic

The predecessor search is nested inside the main traversal, but its right-spine walks do not overlap across separate searches. Account for the total scanned edges before assigning a complexity bound.

## Interview follow-ups

**Can you do it in \(O(n)\) time?**  
Yes. An explicit preorder stack visits each node once and stores pending right subtrees. Another option is reverse preorder: process right, then left, then root while keeping a `prev` pointer. Both use additional storage, either in a stack or in the recursion call stack.

**Why does the constant-space version not need a stack?**  
It changes the tree so that the next preorder node is always reachable through `cur.right`. The tree itself stores the traversal continuation.

**Does the method allocate new list nodes?**  
No. It only changes the existing nodes' `left` and `right` references.

**Is the flattened structure a conventional linked list?**  
It is a right-pointer chain using the same `TreeNode` objects. The node type is unchanged; `left` is always null and `right` acts as `next`.

## References

- [LeetCode 114 — Flatten Binary Tree to Linked List](https://leetcode.com/problems/flatten-binary-tree-to-linked-list/)
- [Kotlin implementation in synchz/leetcode](https://github.com/synchz/leetcode/blob/main/kotlin/0114-flatten-binary-tree-to-linked-list.kt)
- [Python implementation in synchz/leetcode](https://github.com/synchz/leetcode/blob/main/python/0114-flatten-binary-tree-to-linked-list.py)

The repository implementations match the supplied pointer operations and their \(O(n)\) time / \(O(1)\) auxiliary-space comments. The total predecessor-scan work is linear because the right-spine paths inspected by separate scans do not overlap. The code itself is unchanged.
