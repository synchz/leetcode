---
title: "LeetCode 92: Reverse Linked List II"
cover: cover.png
source: article.md
---

**Medium · Top Interview 150 · Linked List · Pointer Rewiring**

Reverse a contiguous range of a singly linked list in place. The useful technique is head insertion: keep the first node of the range fixed, then repeatedly move its next node to the front of the range.

- Problem: [LeetCode 92, Reverse Linked List II](https://leetcode.com/problems/reverse-linked-list-ii/)
- Kotlin: [0092-reverse-linked-list-ii.kt](https://github.com/synchz/leetcode/blob/main/kotlin/0092-reverse-linked-list-ii.kt)
- Python: [0092-reverse-linked-list-ii.py](https://github.com/synchz/leetcode/blob/main/python/0092-reverse-linked-list-ii.py)

![Cover: Reverse Linked List II, with the middle three nodes highlighted](assets/cover.png)

## The task

Given the head of a singly linked list and two 1-indexed positions, `left` and `right`, reverse the nodes between those positions, including both endpoints. The nodes before and after that range must retain their relative order.

For example:

```text
Input:  head = [1, 2, 3, 4, 5], left = 2, right = 4
Output: [1, 4, 3, 2, 5]
```

The constraints are:

- `1 <= n <= 500`
- `-500 <= Node.val <= 500`
- `1 <= left <= right <= n`

The follow-up asks whether the operation can be done in one pass. The supplied implementation makes one traversal to reach the node before the range, then performs exactly `right - left` local rewiring iterations. It does not allocate replacement list nodes.

## Why a normal full-list reversal is the wrong operation

The standard iterative reversal for an entire list walks every node and flips each `next` pointer. That is not enough here because only a subrange should change. The prefix must still point to the new first node of the reversed range, and the new tail of that range must still point to the untouched suffix.

One option is to detach the range, reverse it, and reconnect both ends. That works, but it needs explicit bookkeeping for the segment head, segment tail, predecessor, and successor. It also makes the `left == 1` case a special head replacement unless a dummy node is added.

The implementation below uses a smaller operation. It keeps the original first node of the range in place and moves each following node to the front. The segment is reversed as the loop progresses, and the prefix connection is updated in the same operation.

## The pointer layout

The dummy node points to the original head. `prev` stops immediately before the range. `curr` points to the original first node in the range.

```text
dummy -> 1 -> 2 -> 3 -> 4 -> 5 -> null
          ^    ^
         prev curr
```

The three pointers used inside the loop have distinct jobs:

- `prev` is the node immediately before the changing range. It remains fixed throughout the loop.
- `curr` is the original first node of the range. It becomes the range tail, so it remains fixed too.
- `moved` is `curr.next`, the node that will be moved to the front on this iteration.

The dummy node is not part of the input list. It gives the predecessor a stable location even when `left` is `1`. Returning `dummy.next` therefore works whether or not the original head changes.

## The head-insertion operation

Each iteration changes three links, in this order:

```kotlin
val moved = curr.next!!
curr.next = moved.next
moved.next = prev.next
prev.next = moved
```

The order matters. First save the node after `moved` by assigning it to `curr.next`. Then place `moved` before the current range head. Finally, connect `prev` to `moved`.

After the first two assignments, the node has been removed from its old location. The last two assignments insert it at the front. `curr` does not advance because it is the tail of the partially reversed segment.

The loop runs `right - left` times. A range containing one node needs zero iterations, which is why the early return for `left == right` is safe.

## Dry run: `[1, 2, 3, 4, 5]`, `left = 2`, `right = 4`

The predecessor is node `1`, and `curr` is node `2`. There are three nodes in the requested range, so two head-insertion operations are required.

### Initial state

```text
dummy -> 1 -> 2 -> 3 -> 4 -> 5 -> null
          prev  curr
```

### Iteration 1: move node 3

`moved` is node `3`.

1. `curr.next = moved.next` changes `2.next` to node `4`.
2. `moved.next = prev.next` changes `3.next` to node `2`.
3. `prev.next = moved` changes `1.next` to node `3`.

```text
dummy -> 1 -> 3 -> 2 -> 4 -> 5 -> null
          prev      curr
```

The reversed portion is currently `3 -> 2`. Node `2` remains the tail and still points to the unprocessed suffix beginning at node `4`.

### Iteration 2: move node 4

`moved` is now node `4`, because `curr` is still node `2`.

1. `curr.next = moved.next` changes `2.next` to node `5`.
2. `moved.next = prev.next` changes `4.next` to node `3`.
3. `prev.next = moved` changes `1.next` to node `4`.

```text
dummy -> 1 -> 4 -> 3 -> 2 -> 5 -> null
          prev           curr
```

The range is now `4 -> 3 -> 2`. Its original first node, `2`, has become its tail. The suffix beginning at `5` remains connected.

![Animated pointer trace: each iteration moves the next node to the front of the selected range](assets/reverse-linked-list-ii-flow.gif)

<details>
<summary>Static fallback for the animation</summary>

![Final pointer state after reversing positions 2 through 4](assets/reverse-linked-list-ii-flow.png)

</details>

## Kotlin solution

The following is the repository implementation.

```kotlin
class Solution {
    fun reverseBetween(head: ListNode?, left: Int, right: Int): ListNode? {
        if (head == null || left == right) return head
        val dummy = ListNode(0)
        dummy.next = head
        var prev: ListNode = dummy
        for (i in 0 until left - 1) {
            prev = prev.next!!
        }
        val curr = prev.next!!
        for (i in 0 until right - left) {
            val moved = curr.next!!
            curr.next = moved.next
            moved.next = prev.next
            prev.next = moved
        }
        return dummy.next
    }
}
```

The Kotlin null assertions are safe under the problem constraints. The list contains at least `right` nodes, and `left < right` is the only case that reaches the loop. Therefore `prev.next` exists, and each iteration has a `curr.next` node to move.

`curr` is declared as a `val` because its node identity never changes. The link fields on the node are mutable, but the local reference itself does not need reassignment.

## Python solution

The Python implementation follows the same pointer order.

```python
class Solution:
    def reverseBetween(self, head: Optional[ListNode], left: int, right: int) -> Optional[ListNode]:
        if not head or left == right:
            return head
        dummy = ListNode(0, head)
        prev = dummy
        for _ in range(left - 1):
            prev = prev.next
        curr = prev.next
        for _ in range(right - left):
            moved = curr.next
            curr.next = moved.next
            moved.next = prev.next
            prev.next = moved
        return dummy.next
```

`ListNode(0, head)` initializes the dummy node and its `next` link in one expression. Python does not require a separate non-null assertion because the input constraints guarantee the links used by the loop exist.

Both versions preserve the supplied interface and use the same update order. The implementations are linked above so the article and repository code can be reviewed side by side.

## Correctness

Consider the segment after `k` loop iterations, where `0 <= k <= right - left`.

The following invariant holds:

1. `prev.next` points to the first node of the reversed portion.
2. That reversed portion contains the original nodes at positions `left` through `left + k`, in reverse order.
3. `curr` is still the original node at position `left`, and it is the tail of the reversed portion.
4. `curr.next` points to the first node not yet moved.
5. The prefix before `left` and the suffix after `right` remain connected to the list.

**Initialization.** Before the loop, `k = 0`. The reversed portion contains only the original first node of the range. `prev.next` points to it, `curr` is that same node, and `curr.next` is the next node to move. The invariant holds.

**Maintenance.** The next node is `moved = curr.next`. Setting `curr.next = moved.next` removes it from the unprocessed suffix. Setting `moved.next = prev.next` places it before the existing reversed portion. Setting `prev.next = moved` makes it the new first node. The reversed portion gains exactly one node in the correct order, while `curr` remains its tail. The invariant is preserved.

**Termination.** The loop executes `right - left` times, so the reversed portion contains `right - left + 1` nodes. Those are exactly the nodes from positions `left` through `right`, in reverse order. The suffix connection is preserved by `curr.next`, and the prefix connection is preserved by `prev.next`. Returning `dummy.next` returns the complete modified list.

## Complexity

Let `n` be the number of nodes and `r = right - left + 1` be the length of the reversed range.

| Work | Cost |
|---|---:|
| Walk to the predecessor at position `left - 1` | `O(left)` |
| Head-insert the remaining `r - 1` nodes | `O(r)` |
| Return the resulting head | `O(1)` |
| Total time | `O(left + r)`, bounded by `O(n)` |
| Auxiliary space | `O(1)` |

The loop performs exactly `r - 1` iterations. Each iteration uses a fixed number of pointer reads and writes. No recursion, stack, array, or replacement list nodes are used.

The method is one traversal of the list in the sense required by the follow-up: it advances to the segment boundary once and then processes the segment with local pointer rewiring. It does not first measure the list length or make a second pass to reconnect the suffix.

## Edge cases

| Case | Input | Expected output | Why it matters |
|---|---|---|---|
| Entire list | `[1, 2, 3]`, `left = 1`, `right = 3` | `[3, 2, 1]` | The dummy node acts as the predecessor. |
| Single node range | `[1, 2, 3]`, `left = 2`, `right = 2` | `[1, 2, 3]` | The early return avoids unnecessary rewiring. |
| Head range | `[1, 2, 3]`, `left = 1`, `right = 2` | `[2, 1, 3]` | The returned head is read from `dummy.next`. |
| Tail range | `[1, 2, 3, 4]`, `left = 3`, `right = 4` | `[1, 2, 4, 3]` | The original segment head keeps the suffix connection. |
| Two-node list | `[7, 9]`, `left = 1`, `right = 2` | `[9, 7]` | One head insertion is sufficient. |

## Common mistakes

**Advancing `curr` after moving a node.** `curr` is deliberately fixed. It is the tail of the growing reversed segment. Advancing it would skip the next node that must be moved.

**Changing links before saving the successor.** If the original `moved.next` is overwritten before `curr.next` is updated, the unprocessed suffix can become unreachable. The first assignment preserves that suffix.

**Using `left` and `right` as zero-based indices.** The problem positions are 1-indexed. The predecessor is reached with `left - 1` advances from the dummy node, and the number of moves is `right - left`.

**Returning `head` instead of `dummy.next`.** When `left == 1`, the original head becomes the tail of the reversed segment. The new head is stored in `dummy.next`.

## Trade-offs and interview follow-ups

The head-insertion approach is a good fit when the list is singly linked and the required range is known. It performs the reversal in place with constant auxiliary space.

A detach, reverse, and reconnect implementation can be easier to explain when the interviewer wants the standard whole-list reversal helper reused. Its bookkeeping is more explicit, and it still runs in `O(n)` time and `O(1)` auxiliary space if the reversal is iterative. A stack-based approach is simpler to reason about in some languages, but uses `O(r)` extra space and is unnecessary here.

A useful follow-up is to ask what changes if the input is a doubly linked list. The range boundaries still matter, but each moved node has both `prev` and `next` links to maintain. Another follow-up is whether the same head-insertion pattern can solve range rotation or stable partitioning problems. The key skill is recognizing which node should remain fixed while the other nodes are moved around it.

## References

- [LeetCode 92, official statement and constraints](https://leetcode.com/problems/reverse-linked-list-ii/)
- [Kotlin implementation in synchz/leetcode](https://github.com/synchz/leetcode/blob/main/kotlin/0092-reverse-linked-list-ii.kt)
- [Python implementation in synchz/leetcode](https://github.com/synchz/leetcode/blob/main/python/0092-reverse-linked-list-ii.py)
