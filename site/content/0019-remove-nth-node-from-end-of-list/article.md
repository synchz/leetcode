---
title: "LeetCode 19: Remove Nth Node From End of List"
cover: cover.png
source: article.md
---

**Prikshit Chaudhary | Medium | Top Interview 150 | Linked List, Two Pointers**

![Two pointers locate the predecessor of the node to remove](assets/cover.png)

To delete a node from a singly linked list, finding the node itself is not enough. You need access to its predecessor so that you can redirect the incoming link. When the position is specified relative to the end, a fixed gap between two pointers lets you find that predecessor without first counting the list.

## Problem and constraints

Given the head of a singly linked list and an integer `n`, remove the node at position `n` when counting backward from the tail, then return the updated head. For example, `head = [1,2,3,4,5]`, `n = 2` produces `[1,2,3,5]`. The second node from the end is 4, not 2.

Let `L` be the number of nodes. The official constraints are `1 ≤ L ≤ 30`, `0 ≤ Node.val ≤ 100`, and `1 ≤ n ≤ L`. Values need not be unique. The follow-up asks for a one-pass solution. The input is a finite singly linked list; the valid range of `n` guarantees that the requested node exists.

## Start with the two-pass solution

A direct solution counts the nodes, computes the target's one-based position from the front as `L - n + 1`, then traverses again to its predecessor. With a dummy node before the head, that predecessor is exactly `L - n` links from the dummy. Redirect its `next` to the target's successor.

Counting takes `L` node visits and the second traversal takes `L - n` advances. This is O(L) time and O(1) auxiliary space. It is a perfectly reasonable solution when a second traversal is acceptable. The improvement is not a different asymptotic complexity; it removes the separate counting phase.

## Derive the fixed-gap approach

Suppose we could arrange for one pointer to reach the end exactly when another reaches the predecessor. The distance between those positions is known even before we know the length: it is `n + 1` links if the end is represented by null.

Introduce a dummy node before the head. Both `fast` and `slow` start there. Advance `fast` by `n + 1` links, then advance both pointers together until `fast` becomes null. At that moment, `slow.next` is the target. Assign `slow.next = slow.next.next` and return `dummy.next`.

The dummy is not part of the result. It supplies a predecessor even when the target is the original head. No special deletion branch is necessary.

## Walk through the pointers

Use `[1,2,3,4,5]` and `n = 2`. The initial gap is three links.

![Animated flowchart showing gap creation, paired movement, and bypass of node 4](assets/flow.gif)

| Operation | fast | slow |
|---|---|---|
| Initialize | dummy | dummy |
| Advance fast once | 1 | dummy |
| Advance fast twice | 2 | dummy |
| Advance fast three times | 3 | dummy |
| Move both | 4 | 1 |
| Move both | 5 | 2 |
| Move both | null | 3 |

Before the final paired move, `fast` points to 5 and `slow` points to 2. Which node will `slow` point to when `fast` becomes null? It moves to 3, the predecessor of 4. The assignment changes the link from `3 → 4` to `3 → 5`. The remaining nodes retain their original order.

## Kotlin implementation

```kotlin
class Solution {
    fun removeNthFromEnd(head: ListNode?, n: Int): ListNode? {
        val dummy = ListNode(0)
        dummy.next = head
        var fast: ListNode? = dummy
        var slow: ListNode? = dummy
        repeat(n + 1) { fast = fast?.next }
        while (fast != null) {
            fast = fast?.next
            slow = slow?.next
        }
        slow?.next = slow?.next?.next
        return dummy.next
    }
}
```

`ListNode` is supplied by the judge. Kotlin uses nullable references because `fast` must eventually become null and the returned list may be empty. The safe calls make the pointer assignments legal for nullable types. Under the stated constraints, `slow` and its target are guaranteed to exist at deletion time; the safe calls are not a substitute for validating arbitrary inputs in a production API.

## Python implementation

```python
class Solution:
    def removeNthFromEnd(self, head: Optional[ListNode], n: int) -> Optional[ListNode]:
        dummy = ListNode(0, head)
        fast = slow = dummy
        for _ in range(n + 1):
            fast = fast.next
        while fast:
            fast = fast.next
            slow = slow.next
        slow.next = slow.next.next
        return dummy.next
```

The judge supplies `ListNode` and `Optional`; in a standalone module import `Optional` from `typing` and define the node class. The chained assignment initially points both names to the same dummy object, but reassigning `fast` does not change `slow`. The direct dereferences rely on valid `n` and the invariant below. If `n = L`, the final initial advance reaches `None`, not an invalid dereference.

## Why the algorithm works

Number positions from 0 at the dummy to L at the last real node, and assign the null endpoint position L + 1. The target has position L - n + 1, so its predecessor has position L - n.

**Initialization:** After `n + 1` advances, `fast` has position n + 1 and `slow` has position 0. The gap is exactly n + 1. Since n ≤ L, all these advances start from existing nodes.

**Maintenance:** Each iteration advances both pointers by one link. Their position difference remains n + 1. No links change during the search.

**Termination:** Each iteration moves `fast` closer to null. When it reaches position L + 1, the invariant gives `slow = (L + 1) - (n + 1) = L - n`. Thus `slow.next` is exactly the target. Redirecting that single link bypasses the target and preserves every other node in order. Returning `dummy.next` returns the correct head even if the first node was removed.

## Complexity and trade-offs

The initial loop performs n + 1 advances. The paired loop performs L - n iterations, each advancing two pointers. In total there are `2L - n + 1` pointer advances, plus constant-time initialization and rewiring. The running time is Θ(L), including when the target is the head. The fast pointer makes one forward traversal and the slow pointer follows behind; one pass does not mean that each node is accessed only once.

Auxiliary space is Θ(1): one dummy node, two references and constant-size counters. The output reuses existing nodes and requires no new list storage. A stack-based alternative can also locate the predecessor in one forward traversal, but retains Θ(L) references. A recursive solution uses Θ(L) call-stack space. The two-pass counting solution remains useful when simplicity matters more than avoiding a separate scan.

## Edge cases and common mistakes

| Input | n | Expected output | Reason |
|---|---:|---|---|
| `[1]` | 1 | `[]` | Dummy becomes the only predecessor |
| `[1,2]` | 2 | `[2]` | Remove the head |
| `[1,2]` | 1 | `[1]` | Remove the tail |
| `[1,2,3,4,5]` | 2 | `[1,2,3,5]` | Remove an interior node |
| `[7,7,7]` | 2 | `[7,7]` | Position, not value, determines removal |

A common off-by-one error is advancing `fast` only `n` times while keeping the same `while (fast != null)` condition. That places `slow` on the target rather than its predecessor. An alternative convention advances `fast` by `n` and stops when `fast.next` is null. Both conventions work, but their initialization and stopping conditions must agree.

Another mistake is returning the original `head` after deleting its node. The dummy's next reference is the authoritative head after mutation.

## When to recognize this pattern

Use a fixed-gap pair when a singly linked structure must be processed relative to its end and the offset is known. Finding the kth node from the end is a related problem, but it needs the target rather than the predecessor. Derive the gap from the desired stopping position instead of memorizing a loop boundary.

In an interview, explain what changes if `n` may exceed the length. The current implementations assume valid input. A general-purpose API should detect exhaustion during gap creation and define whether to reject the request or leave the list unchanged before mutating any link.

## References

- [Official LeetCode problem](https://leetcode.com/problems/remove-nth-node-from-end-of-list/)
- Solution source: Kotlin `kotlin/0019-remove-nth-node-from-end-of-list.kt` and Python `python/0019-remove-nth-node-from-end-of-list.py` in the author's LeetCode repository.
