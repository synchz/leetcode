---
title: "LeetCode 86: Partition List"
cover: 00-cover.png
source: article.md
---

**Medium · Top Interview 150 · Linked list · Stable partitioning**

The important detail in this problem is that the two partitions must keep their original order. A node with value `x` belongs in the second partition, and nodes must be relinked without allocating a replacement list.

The clean solution builds two chains in one traversal. One chain holds values strictly less than `x`; the other holds values greater than or equal to `x`. Once the traversal ends, connect the chains.

![Cover: Partition List using two stable linked-list chains](assets/00-cover.png)

## Problem statement

Given the head of a singly linked list and an integer `x`, rearrange the list so that every node with a value less than `x` appears before every node with a value greater than or equal to `x`.

The relative order of nodes within each partition must remain the same as in the input. Return the head of the rearranged list.

This is a node-relinking problem. The required output is not a sorted list. Values on either side of the boundary retain their encounter order.

### Example 1

```text
Input:  head = [1,4,3,2,5,2], x = 3
Output: [1,2,2,4,3,5]
```

The values below `3` are encountered as `1, 2, 2`. The remaining values are encountered as `4, 3, 5`. Both sequences keep their original order.

### Example 2

```text
Input:  head = [2,1], x = 2
Output: [1,2]
```

A value equal to `x` belongs to the second partition because the comparison is strictly `value < x`.

### Constraints

- The number of nodes is between `0` and `200`.
- `-100 <= Node.val <= 100`.
- `-200 <= x <= 200`.

The small input bound does not change the intended technique. A single pass with constant auxiliary space is sufficient.

## Why a direct rearrangement is easy to get wrong

A tempting approach is to scan for a node below `x`, move it to the front, and continue. That can reverse the relative order of nodes or make pointer updates depend on whether the current node is the head, middle, or tail.

For example, repeatedly inserting qualifying nodes at the front would transform the qualifying sequence `1, 2, 2` into `2, 2, 1`. The partition boundary would be correct, but the stability requirement would be broken.

A second risk is losing the next node while rewiring the current node. Linked-list operations change links, not just positions in an array. The traversal pointer must advance using the current node's original `next` reference.

Two independent tail pointers avoid both problems. Each encountered node is appended to the end of exactly one chain, so order is preserved naturally.

## Build two chains with dummy heads

Create two dummy nodes:

- `lessHead` anchors the chain containing values below `x`.
- `moreHead` anchors the chain containing values greater than or equal to `x`.

The corresponding tail pointers, `less` and `more`, always identify the last real node appended to each chain. Initially, each tail points to its dummy node.

For every input node `cur`:

1. Check `cur.val < x`.
2. Append `cur` after the matching tail.
3. Move that tail to `cur`.
4. Advance `cur` to the next input node.

The dummy nodes remove special handling for the first node in either partition. The final head is always `lessHead.next`, even when the less-than partition is empty.

### The pointer invariant

At the start of each loop iteration:

- `lessHead.next` reaches exactly the nodes already visited whose values are below `x`, in their original relative order.
- `moreHead.next` reaches exactly the visited nodes whose values are at least `x`, also in their original relative order.
- `less` and `more` point to the final real node in their respective chains, or to the dummy when that chain is empty.
- `cur` points to the first input node that has not yet been classified.

Appending the current node extends one chain by exactly one node. Since the node is appended at the tail, the relative order is unchanged. Advancing `cur` then reduces the number of unprocessed nodes by one.

## Walk through the example

Use `head = [1,4,3,2,5,2]` and `x = 3`.

The animated trace shows the current node and both chains after each classification.

![Animated flow showing stable partitioning](assets/01-partition-flow.gif)

| Current value | Decision | Less chain | More chain |
|---:|---|---|---|
| Start | Both chains are empty | `[]` | `[]` |
| 1 | `1 < 3` | `[1]` | `[]` |
| 4 | `4 >= 3` | `[1]` | `[4]` |
| 3 | `3 >= 3` | `[1]` | `[4,3]` |
| 2 | `2 < 3` | `[1,2]` | `[4,3]` |
| 5 | `5 >= 3` | `[1,2]` | `[4,3,5]` |
| 2 | `2 < 3` | `[1,2,2]` | `[4,3,5]` |

The final order inside each chain matches the order in which those values appeared in the input. Notice that `3` stays in the second chain. The condition is `< x`, not `<= x`.

At the end of the scan, the two chains are:

```text
less:  1 → 2 → 2
more:  4 → 3 → 5
```

Two pointer operations finish the result:

```text
more.next = null
less.next = moreHead.next
```

The first operation is important. The original nodes still carry their old `next` references until those links are overwritten. Explicitly terminating the second chain prevents a stale link from reconnecting nodes that have already been rearranged.

The final list is:

```text
1 → 2 → 2 → 4 → 3 → 5 → null
```

![Static fallback for the animated partition trace](assets/02-partition-flow-fallback.png)

## Kotlin solution

File: [`kotlin/0086-partition-list.kt`](https://github.com/synchz/leetcode/blob/main/kotlin/0086-partition-list.kt)

```kotlin
class Solution {
    fun partition(head: ListNode?, x: Int): ListNode? {
        val lessHead = ListNode(0)
        val moreHead = ListNode(0)
        var less = lessHead
        var more = moreHead
        var cur = head
        while (cur != null) {
            if (cur.`val` < x) {
                less.next = cur
                less = cur
            } else {
                more.next = cur
                more = cur
            }
            cur = cur.next
        }
        more.next = null
        less.next = moreHead.next
        return lessHead.next
    }
}
```

`lessHead` and `moreHead` are sentinels. They simplify the empty-partition case because the algorithm can always append through a tail pointer.

The Kotlin property is named `` `val` `` because `val` is a Kotlin keyword. The backticks are part of the supplied `ListNode` interface convention on LeetCode.

The loop reads `cur.next` only after appending `cur`. Appending changes the previous tail's link; it does not change the current node's own `next` reference. Therefore `cur = cur.next` advances to the next node from the original traversal.

The final `more.next = null` is not optional. It cuts any old successor link still present on the last node of the second chain.

## Python solution

File: [`python/0086-partition-list.py`](https://github.com/synchz/leetcode/blob/main/python/0086-partition-list.py)

```python
class Solution:
    def partition(self, head: Optional[ListNode], x: int) -> Optional[ListNode]:
        less_head = ListNode()
        more_head = ListNode()
        less, more = less_head, more_head
        cur = head
        while cur:
            if cur.val < x:
                less.next = cur
                less = cur
            else:
                more.next = cur
                more = cur
            cur = cur.next
        more.next = None
        less.next = more_head.next
        return less_head.next
```

The Python version follows the same pointer updates. `less, more = less_head, more_head` initializes both tails in one assignment. The judge provides `Optional` and `ListNode` in the submission environment; no additional imports are needed in the supplied method.

Both implementations reuse the original nodes. They do not create a new data node for each value.

## Correctness argument

The loop invariant describes the two partial chains and the unprocessed suffix.

**Initialization:** Before the first iteration, no input node has been visited. Both dummy-headed chains are empty, both tails point to their dummy nodes, and `cur` points to the original head. The invariant holds.

**Maintenance:** Assume the invariant holds before processing `cur`. If `cur.val < x`, the algorithm links `cur` after `less` and advances `less`. Otherwise, it links `cur` after `more` and advances `more`. In either case, the node is appended after every previously visited node in that partition. This preserves relative order and classifies the current node exactly once. Advancing `cur` leaves the remaining suffix unprocessed. The invariant holds for the next iteration.

**Termination:** Each iteration advances `cur` by one node. The list is finite, so eventually `cur` becomes `null`. At that point every original node belongs to exactly one chain, and the invariant guarantees that both chains are stable and correctly classified. Setting `more.next = null` terminates the second chain. Connecting `less.next` to `moreHead.next` concatenates the two partitions. The returned head therefore contains all nodes below `x` first, followed by all nodes greater than or equal to `x`, with relative order preserved in each group.

## Complexity analysis

Let `n` be the number of nodes in the input list.

| Resource | Complexity | Reason |
|---|---:|---|
| Time | `O(n)` | Each node is visited and classified once. Each append and pointer update takes constant time. |
| Auxiliary space | `O(1)` | The algorithm uses two dummy nodes and a fixed number of references. |
| New data nodes | `0` | Existing nodes are relinked; their values are not copied into replacement nodes. |

The final concatenation and tail termination are constant-time operations. There is no recursion, sorting, array conversion, or per-node allocation hidden in the implementation.

The two dummy nodes are constant auxiliary storage. They do not make the algorithm `O(n)` space.

## Edge cases worth checking

| Input | `x` | Expected output | What it checks |
|---|---:|---|---|
| `[]` | 5 | `[]` | Both partitions are empty. |
| `[1,2,2]` | 5 | `[1,2,2]` | The second partition is empty. |
| `[5,6,7]` | 5 | `[5,6,7]` | The first partition is empty and equality goes to the second. |
| `[3,1,3,2]` | 3 | `[1,2,3,3]` | Values equal to `x` remain in the second partition. |
| `[-2,4,-1,3]` | 0 | `[-2,-1,4,3]` | Negative values and stable order. |
| `[2,1,2,1]` | 2 | `[1,1,2,2]` | Repeated values on both sides of the boundary. |

For the empty list, both dummy nodes remain unlinked. The final connection assigns `lessHead.next` to `moreHead.next`, which is also `null`, so the method returns `null` safely.

When every node belongs to the second partition, `less` remains at `lessHead`. Connecting it to `moreHead.next` returns the second chain. When every node belongs to the first partition, `moreHead.next` is `null`, and the explicit termination leaves the first chain intact.

## Common mistakes

- **Using `<= x`:** Nodes equal to `x` belong in the second partition. The condition must be strictly `< x`.
- **Prepending instead of appending:** Inserting each qualifying node at the front reverses its relative order.
- **Forgetting `more.next = null`:** The tail can retain an old link into the original list, creating an incorrect chain or cycle.
- **Advancing through a link after overwriting it:** Keep the traversal reference separate from the partition tails. The current node's successor is used to continue the scan.
- **Allocating replacement nodes:** That is unnecessary. The task asks for a rearrangement, and the supplied solutions reuse the original nodes.

## When this pattern is useful

The two-chain technique is useful when a linked list must be divided into stable groups based on a predicate. The predicate can be a threshold, a node category, or a property computed from each node.

The same structure appears in stable filtering and list bucketing. The key conditions are that every input node belongs to one group, the group decision can be made during one traversal, and original order must be preserved within each group.

If the requirement changes to sorting either partition, this algorithm is no longer enough. It only separates nodes around a boundary; it does not order values inside either side.

## References

- [LeetCode 86: Partition List](https://leetcode.com/problems/partition-list/)
- [Kotlin implementation](https://github.com/synchz/leetcode/blob/main/kotlin/0086-partition-list.kt)
- [Python implementation](https://github.com/synchz/leetcode/blob/main/python/0086-partition-list.py)

---

*Article package for GitHub Pages: `synchz.github.io/leetcode`.*
