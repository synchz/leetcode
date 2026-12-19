---
title: "LeetCode 117: Populate the Next Pointers in a Sparse Binary Tree Without a Queue"
cover: cover.png
source: article.md
---

**Medium · Top Interview 150 · Binary Tree · Breadth-First Search · Linked List**

[Problem statement](https://leetcode.com/problems/populating-next-right-pointers-in-each-node-ii/) · [Kotlin solution](https://github.com/synchz/leetcode/blob/main/kotlin/0117-populating-next-right-pointers-in-each-node-ii.kt) · [Python solution](https://github.com/synchz/leetcode/blob/main/python/0117-populating-next-right-pointers-in-each-node-ii.py)

![LeetCode 117 cover: connect a sparse binary tree without a queue](assets/cover.png)

The interesting part of this problem is not connecting two children. It is connecting nodes that belong to the same level when their parents are separated by missing children.

A normal breadth-first search solves the problem with a queue. The follow-up asks for constant extra space. We can meet that requirement by using the `next` pointers already built for the current level to traverse it, while constructing the next level in place.

## 1. Understand the task

Each tree node has four fields:

- `val`: the node value.
- `left` and `right`: its children.
- `next`: the node immediately to its right on the same level, or `null` if there is no such node.

The input tree is not necessarily perfect. A node can have only a left child, only a right child, both children, or no children.

For example:

```text
Input:
             1
           /   \
          2     3
         / \     \
        4   5     7

Expected next chains:
Level 0: 1 → null
Level 1: 2 → 3 → null
Level 2: 4 → 5 → 7 → null
```

The serialized output for the official example is:

```text
Input:  [1,2,3,4,5,null,7]
Output: [1,#,2,3,#,4,5,7,#]
```

The `#` marker represents the end of a level. Notice that `5` must point to `7`, even though `5` and `7` are not siblings.

The constraints are small enough for several approaches, but the follow-up is the important design constraint: use only constant auxiliary space. The tree contains between 0 and 6,000 nodes, and each value is between -100 and 100.

## 2. A straightforward solution: breadth-first search

The natural approach is level-order traversal:

1. Put the root in a queue.
2. Record the number of nodes currently in the queue. That is the width of this level.
3. Remove exactly that many nodes.
4. Link each removed node to the next removed node.
5. Add each non-null child to the queue.
6. Repeat for the next level.

The queue gives us a clean boundary between levels. A `previous` pointer connects adjacent nodes as they leave the queue.

This approach takes **O(n) time** because each node is enqueued and dequeued once. Its auxiliary space is **O(w)**, where `w` is the maximum width of the tree. In the worst case, a level can contain O(n) nodes, so the worst-case auxiliary space is O(n).

That is correct, but it stores information that the node structure can already represent. Once a level has been connected, its `next` pointers form the traversal structure we need.

## 3. Reuse the current level as the queue

The key observation is:

**After a level has been connected, its `next` pointers are a linked list from left to right.**

We can walk that linked list directly. While visiting each node, append its non-null left child and then its non-null right child to a linked list for the next level.

This creates a two-level process:

- `head` points to the first node of the current level.
- `cur` walks across the current level using `cur.next`.
- `dummy` is a temporary anchor for the next level.
- `tail` points to the last child appended to that next-level chain.

At the end of the pass, `dummy.next` is the first node of the next level. We assign it to `head` and repeat.

### Why use a dummy node?

The first child in a level needs special treatment if we do not use a dummy node. We would need a conditional to decide whether the child becomes the head or follows an existing tail.

The dummy node removes that branch.

Initially, `tail` points to `dummy`. Appending any child follows the same two assignments:

```text
tail.next = child
tail = child
```

The first append sets `dummy.next`. Every later append extends the chain.

The dummy node is not part of the input tree. It is a single temporary helper object reused for every level.

## 4. Walk through the pointer updates

Use this tree:

```text
             1
           /   \
          2     3
         / \     \
        4   5     7
```

All `next` pointers start as `null`.

### Pass 1: construct level 1

`head` is node `1`. Reset `dummy.next` to `null`, set `tail = dummy`, and set `cur = head`.

Node `1` has two children. Process them in left-to-right order:

| Operation | `dummy.next` | `tail` |
|---|---:|---:|
| Initial state | null | dummy |
| Append left child 2 | 2 | 2 |
| Append right child 3 | 2 | 3 |

The next-level chain is now:

```text
dummy → 2 → 3 → null
```

The inner loop ends because node `1` has no `next` neighbor. Set `head = dummy.next`, which moves the traversal to node `2`.

### Pass 2: construct level 2

The current level is already linked:

```text
2 → 3 → null
```

Reset the dummy pointer and tail before building the next chain.

First, visit node `2`:

- Append its left child `4`.
- Append its right child `5`.

Then `cur = cur.next` moves to node `3`.

Node `3` has no left child and has right child `7`:

- The left-child check does nothing.
- Append `7` after `5`.

The chain becomes:

```text
dummy → 4 → 5 → 7 → null
```

The important detail is that the algorithm does not try to connect siblings directly. It visits every parent in the current level and appends all existing children in traversal order.

### Pass 3: process the leaves

`head` is now node `4`. The current level is:

```text
4 → 5 → 7 → null
```

None of these nodes has children. The dummy node receives no child, so `dummy.next` remains `null`.

The outer loop terminates.

The completed chains are:

```text
1 → null
2 → 3 → null
4 → 5 → 7 → null
```

### Animated pointer trace

The animation follows the same example and operation order as the code.

![Animated level construction: append non-null children in left-to-right order](assets/level-construction.gif)

If the GIF does not play in a preview, use the static trace:

![Static fallback showing the three completed levels](assets/level-construction-static.png)

## 5. Kotlin implementation

The following is the verified repository implementation.

```kotlin
class Solution {
    fun connect(root: Node?): Node? {
        val dummy = Node(0)
        var head = root
        while (head != null) {
            dummy.next = null
            var tail = dummy
            var cur = head
            while (cur != null) {
                cur.left?.let { tail.next = it; tail = it }
                cur.right?.let { tail.next = it; tail = it }
                cur = cur.next
            }
            head = dummy.next
        }
        return root
    }
}
```

A few lines carry most of the algorithm:

- `dummy.next = null` resets the next-level head before each pass. This is essential because the same dummy node is reused.
- `var tail = dummy` makes the first append use the same logic as every later append.
- `cur.left?.let { ... }` appends the left child only when it exists.
- `cur.right?.let { ... }` appends the right child after the left child, preserving level order.
- `cur = cur.next` traverses the current level using links established by the previous outer-loop iteration.
- `head = dummy.next` advances to the next level. If no children were found, it becomes `null` and the loop ends.

The `let` blocks update the tail immediately after assigning the previous tail's `next`. That update order is important: the next child must be linked after the most recently appended node, not after the dummy or an earlier child.

## 6. Python implementation

The Python version uses the same pointer strategy and the same order of operations.

```python
class Solution:
    def connect(self, root: 'Node') -> 'Node':
        dummy = Node(0)
        head = root
        while head:
            dummy.next = None
            tail = dummy
            cur = head
            while cur:
                if cur.left:
                    tail.next = cur.left
                    tail = tail.next
                if cur.right:
                    tail.next = cur.right
                    tail = tail.next
                cur = cur.next
            head = dummy.next
        return root
```

Python spells out the two append operations. The logic is identical to Kotlin.

The type annotation accepts the LeetCode-provided `Node` type. The platform supplies the node definition, so a separate class definition is not required in the submitted solution.

Both implementations mutate the existing `next` pointers and return the original root. They do not create replacement tree nodes. The one dummy node is only a temporary linked-list anchor.

## 7. Correctness argument

We can prove correctness by induction over tree levels.

**Invariant:** At the start of each outer-loop iteration, `head` is the first node of the current level, and following `next` visits every node on that level exactly once in left-to-right order. The current level's final node has `next = null`.

**Base case:** The first level contains only the root. Its `next` pointer is initially `null`, so the invariant holds. For an empty tree, `head` is `null` and the algorithm returns immediately.

**Inductive step:** Assume the invariant holds for the current level. The inner loop visits each node exactly once from left to right. For each node, it considers the left child before the right child and skips missing children. Therefore, the appended sequence contains every existing child of the current level exactly once, in left-to-right level order.

The dummy node identifies the first appended child. Each append links the new child after the previous tail and advances the tail. Consequently, the constructed chain contains exactly the next level's nodes in the required order.

The last appended node is not assigned a successor during this pass. Its `next` pointer is therefore `null` under the problem's initial-null assumption. The next outer iteration starts at `dummy.next`, so the invariant holds for the next level.

**Termination:** Each outer iteration processes one tree level. A finite tree has finite height, and a leaf level produces no children. The next `head` becomes `null`, so the algorithm terminates.

Thus, every node's `next` pointer references its immediate right neighbor on the same level, or `null` when no such neighbor exists.

## 8. Complexity analysis

Let:

- `n` be the total number of nodes.
- `h` be the height of the tree.
- `w` be the maximum number of nodes on any one level.

| Cost | Complexity | Reason |
|---|---:|---|
| Time | O(n) | Every node is visited once by the inner loop. |
| Auxiliary space | O(1) | One dummy node and a fixed number of references. |
| Queue storage | O(1) | No queue is used. |
| Recursion stack | O(1) | The algorithm is iterative. |

The total work across all levels is O(n), not O(nh). Although there is an outer loop per level, the inner loop visits only the nodes belonging to that particular level. Every node belongs to exactly one level.

The temporary dummy node does not grow with the input. The algorithm also does not allocate a collection proportional to the width or height of the tree.

The O(1) auxiliary-space claim excludes the input tree itself, which is modified in place.

## 9. Edge cases worth checking

| Input shape | Expected next chains | What it checks |
|---|---|---|
| Empty tree | No chains | The outer loop is skipped. |
| Single node | `1` | No children are appended. |
| Only left children | `1`, `2`, `3` | The algorithm does not require right children. |
| Only right children | `1`, `2`, `3` | The algorithm does not require left children. |
| Missing child between parents | `2 → 3`, then `4 → 7` | Children from different parents are connected. |
| Multiple sparse levels | Each level linked left to right | The current-level traversal uses the previously built links. |

A particularly useful test is a tree where the first parent has no children but a later parent does. The next level's head must be the first child found anywhere in the current level, not necessarily the left child of the first parent.

Another useful test is a level containing a mixture of left-only, right-only, and two-child parents. This checks that child order is preserved across parent boundaries.

## 10. Common mistakes

**Connecting only siblings.** A parent's right child is not necessarily the next node on the level. The next node may be a child of a later parent.

**Assuming every parent has two children.** That assumption works for Problem 116's perfect binary tree, not this problem. Check each child independently.

**Forgetting to reset `dummy.next`.** The dummy node is reused. Without resetting it, a later level with no children could accidentally reuse a stale head.

**Moving `tail` before linking the child.** The correct order is to link the child through the existing tail, then advance the tail to that child.

**Using the new level to continue the current pass.** The inner loop must traverse `cur.next`, which belongs to the current level. Only after that pass ends should `head` move to `dummy.next`.

**Leaving stale `next` pointers on a reused or modified tree.** LeetCode's input contract states that the initial `next` pointers are null. If adapting this algorithm to arbitrary pre-populated structures, explicitly define how stale links are cleared. The current implementation relies on the stated input contract.

## 11. When this pattern is useful

This is a useful example of reusing links that an algorithm has already established.

The current level acts as a traversal structure. The next level is built as a second linked list. The algorithm never needs to hold all nodes of a level in a separate queue.

The same reasoning is useful whenever a data structure contains enough connectivity to drive the next phase of traversal. Before introducing another collection, check whether the current structure can safely serve as the worklist.

The trade-off is that the implementation depends on a clear invariant: the current level's `next` pointers must already be correct. If that invariant is not available, a conventional queue is simpler and less error-prone.

## 12. Interview follow-ups

**Can this be solved with BFS?** Yes. A queue-based level-order traversal is straightforward and takes O(n) worst-case auxiliary space.

**Why is the current-level traversal safe?** The current level was fully connected during the previous iteration. The algorithm modifies children-level `next` pointers, not the `next` chain it is currently following.

**Why is the dummy node outside the tree?** It is only a temporary anchor. It is never assigned as a child and is never returned.

**Could recursion solve it?** Yes, but a recursive implementation needs careful right-to-left ordering or additional tracking to find the next available node across sparse branches. The iterative version makes the constant-space behavior explicit.

**What changes if the tree is perfect?** Problem 116 can use the parent-child relationships more directly because every internal node has both children and all leaves share a level. Problem 117 removes those assumptions, so the algorithm must search across the entire current level for the next available children.

## 13. Source and implementation

- Official problem: [LeetCode 117](https://leetcode.com/problems/populating-next-right-pointers-in-each-node-ii/)
- Kotlin: [`kotlin/0117-populating-next-right-pointers-in-each-node-ii.kt`](https://github.com/synchz/leetcode/blob/main/kotlin/0117-populating-next-right-pointers-in-each-node-ii.kt)
- Python: [`python/0117-populating-next-right-pointers-in-each-node-ii.py`](https://github.com/synchz/leetcode/blob/main/python/0117-populating-next-right-pointers-in-each-node-ii.py)

The repository implementations linked above are the implementations explained in this article.
