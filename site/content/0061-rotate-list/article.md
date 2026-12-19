---
title: "LeetCode 61: Rotate List by Closing the List and Cutting It Once"
cover: lc61-cover.png
source: article.md
---

![LeetCode 61 cover. A list 1, 2, 3, 4, 5 is rotated right by two positions to become 4, 5, 1, 2, 3. The effective shift is k modulo n, and the algorithm uses O(n) time and O(1) auxiliary space.](assets/lc61-cover.png)

**Problem:** [61. Rotate List](https://leetcode.com/problems/rotate-list/)  
**Difficulty:** Medium  
**Study plan:** Top Interview 150  
**Topics:** Linked List, Two Pointers

## The problem

Given the head of a singly linked list and a non-negative integer `k`, rotate the list to the right by `k` positions. Every node must remain in the result, and the relative order of nodes must be preserved within the two resulting parts.

For example:

```text
Input:  head = [1, 2, 3, 4, 5], k = 2
Output:       [4, 5, 1, 2, 3]
```

The final two nodes move to the front. The important constraint is that `k` can be as large as `2 * 10^9`, while the list can contain at most 500 nodes. A solution that performs one complete rotation per unit of `k` does unnecessary work.

The official constraints are:

- The number of nodes is between `0` and `500`.
- Each node value is between `-100` and `100`.
- `0 <= k <= 2 * 10^9`.

## Start with the position of the new head

A right rotation moves the last `k` nodes in front of the original head. If the list has `n` nodes, rotating by `n` positions returns the original list. The same is true for any multiple of `n`.

That gives the first reduction:

\[
\text{shift} = k \bmod n
\]

Only `shift` matters. If it is zero, the list is already in the required order and the method can return the original head.

For a non-zero shift, the new head is the node at zero-based position `n - shift`. The node immediately before it, at position `n - shift - 1`, becomes the new tail.

For `[1, 2, 3, 4, 5]` and `k = 2`:

- `n = 5`
- `shift = 2 % 5 = 2`
- New tail index = `5 - 2 - 1 = 2`, which contains `3`.
- New head is the next node, which contains `4`.

We only need to locate that cut and reconnect the list.

## Why the temporary cycle helps

The old tail is already the node that must point to the old head after rotation. Connecting `tail.next = head` makes the list circular for a moment.

Once the cycle exists, the nodes are in a continuous ring. We can walk from the old head to the new tail, save `newTail.next` as the new head, and set `newTail.next = null` to restore a normal singly linked list.

The operation order matters:

1. Find the old tail and count the nodes in the same traversal.
2. Normalize `k` with modulo and return early if the effective shift is zero.
3. Connect the old tail to the old head.
4. Walk to index `n - shift - 1`.
5. Save the next node as the new head, then cut the link after the new tail.

The temporary cycle is safe because the algorithm has already found the exact cut point before it returns. The list is not left circular.

## Walk through the example

Input: `[1, 2, 3, 4, 5]`, `k = 2`.

| Step | `tail` / `newTail` | Pointer operation | List state |
|---|---|---|---|
| Count | `tail = 5`, `n = 5` | Walk to the final node | `1 -> 2 -> 3 -> 4 -> 5 -> null` |
| Normalize | `shift = 2` | `2 % 5` | No pointer changes |
| Close | `tail = 5` | `5.next = 1` | `1 -> 2 -> 3 -> 4 -> 5 -> 1 ...` |
| Find cut | `newTail = 3` | Advance two links from node `1` | Cycle remains intact |
| Save head | `newHead = 4` | Read `newTail.next` | Cycle remains intact |
| Cut | `newTail = 3` | `3.next = null` | `4 -> 5 -> 1 -> 2 -> 3 -> null` |

![Animated flow of Rotate List. The list is counted, closed into a cycle, traversed to the new tail, and cut to return the new head.](assets/lc61-operation-flow.gif)

*The highlighted node marks the current pointer target. The cycle is temporary, and the final frame shows the restored list.*

The key index is zero-based. Starting at node `1`, the loop runs `n - shift - 1 = 2` times, so `newTail` ends at node `3`. The next node is saved before the link is removed. If the code cut first, it would lose the reference to the new head.

## Kotlin solution

File: `kotlin/0061-rotate-list.kt`

```kotlin
class Solution {
    fun rotateRight(head: ListNode?, k: Int): ListNode? {
        if (head == null || head.next == null || k == 0) return head
        var n = 1
        var tail: ListNode = head
        while (tail.next != null) {
            tail = tail.next!!
            n++
        }
        val shift = k % n
        if (shift == 0) return head
        tail.next = head
        var newTail: ListNode = head
        for (i in 0 until n - shift - 1) {
            newTail = newTail.next!!
        }
        val newHead = newTail.next
        newTail.next = null
        return newHead
    }
}
```

The initial guard handles an empty list, a one-node list, and `k == 0`. These cases do not need a traversal or any pointer updates.

`n` starts at one because `head` is already the first node. The traversal advances `tail` until its `next` reference is null, counting each additional node. At that point, `tail` is the original final node.

Kotlin's `k` is an `Int`, and the problem's upper bound of two billion fits in that type. The modulo operation also keeps the number of pointer advances bounded by the list length.

The non-null assertions in the two traversal loops are safe under the loop bounds and the established list structure. The first loop checks `tail.next != null` before advancing. The second loop advances at most `n - shift - 1` links, which stops at a node that exists in a list of length `n`.

## Python solution

File: `python/0061-rotate-list.py`

```python
class Solution:
    def rotateRight(self, head: Optional[ListNode], k: int) -> Optional[ListNode]:
        if not head or not head.next or k == 0:
            return head
        n = 1
        tail = head
        while tail.next:
            tail = tail.next
            n += 1
        k %= n
        if k == 0:
            return head
        tail.next = head
        new_tail = head
        for _ in range(n - k - 1):
            new_tail = new_tail.next
        new_head = new_tail.next
        new_tail.next = None
        return new_head
```

LeetCode supplies `ListNode` and the `Optional` annotation in its Python environment. A standalone file needs the corresponding imports and node definition, but they are not part of the submitted method here.

The Python implementation follows the same pointer order. `k %= n` updates `k` to the effective shift, while Kotlin stores the normalized value in `shift`. This difference does not change the algorithm.

## Correctness

Let the original list contain `n` nodes, and let `shift = k % n`.

If `shift == 0`, a right rotation by `k` positions is a rotation by a whole number of list lengths. Returning the original head is correct.

Otherwise, the first `n - shift` nodes must appear after the final `shift` nodes. The node at index `n - shift - 1` is therefore the last node of the first part. The node after it is the first node of the final part, so that node must become the new head.

After the first traversal, `tail` is the original final node. Setting `tail.next = head` joins the two parts into one cycle without dropping or duplicating a node. The second traversal advances exactly `n - shift - 1` links, placing `newTail` at the last node of the first part. Saving `newTail.next` therefore saves the first node of the final part. Setting `newTail.next = null` separates the cycle at the required boundary.

The resulting list starts at the old node at index `n - shift`, continues through the old tail, then continues from the old head through index `n - shift - 1`. That is exactly a right rotation by `shift`, and because `shift` is congruent to `k` modulo `n`, it is the required rotation by `k`.

Every original node remains reachable exactly once from the returned head, and the final tail points to null. The algorithm is correct.

## Complexity analysis

Let `n` be the number of nodes in the list.

| Operation | Work | Time |
|---|---|---|
| Early guard | Check empty, singleton, or zero rotation | `O(1)` |
| Count and find tail | Visit each link once | `O(n)` |
| Normalize rotation | One modulo operation | `O(1)` |
| Find new tail | Advance `n - shift - 1` links | `O(n)` |
| Reconnect and cut | Two pointer assignments | `O(1)` |

The total time is `O(n)`. The list is traversed at most twice, regardless of how large `k` is.

The algorithm stores a fixed number of references and integers. It does not allocate an array, create new list nodes, or use recursion. Auxiliary space is `O(1)`. The returned list reuses the original nodes, so output storage is not additional space.

## Edge cases worth checking

| Input list | `k` | Expected result | Reason |
|---|---:|---|---|
| `[]` | `7` | `[]` | Empty list returns immediately |
| `[1]` | `9` | `[1]` | A single node cannot change order |
| `[1, 2, 3]` | `0` | `[1, 2, 3]` | No rotation requested |
| `[1, 2, 3]` | `3` | `[1, 2, 3]` | Full-length rotation |
| `[1, 2, 3]` | `4` | `[3, 1, 2]` | `4 % 3 = 1` |
| `[1, 2, 3, 4, 5]` | `2` | `[4, 5, 1, 2, 3]` | Standard example |

The second official example is `[0, 1, 2]` with `k = 4`. Its length is three, so the effective shift is one. The new tail is node `1`, and the returned list is `[2, 0, 1]`.

## Common mistakes

**Rotating one step at a time.** This repeats pointer work for every unit of `k`. Since `k` can reach two billion, normalize it with modulo before changing links.

**Using `n - shift` as the number of loop advances.** That lands on the new head rather than the new tail. The loop must stop one node earlier, at `n - shift - 1`.

**Cutting before saving the new head.** Once `newTail.next` is set to null, the remainder of the cycle is no longer reachable from `newTail`. Save the reference first.

**Forgetting to close the list.** Without `tail.next = head`, the old tail cannot connect to the original prefix after the cut.

**Returning the old head.** The returned reference must be `newHead`, because the head changes whenever `shift` is non-zero.

## A useful alternative: two pointers with a fixed gap

After finding the length and reducing `k`, another implementation can place a fast pointer `shift` nodes ahead of a slow pointer. Move both until fast reaches the old tail. The slow pointer then sits at the new tail. This avoids a second traversal from the original head, but it still needs the length pass and careful pointer handling.

The supplied implementation is straightforward because the cut position follows directly from the length. It is also easy to audit: close the cycle, locate the new tail, save the new head, and cut. For this problem, the extra simplicity is worth the short second walk.

## Related problems

- [19. Remove Nth Node From End of List](https://leetcode.com/problems/remove-nth-node-from-end-of-list/): locate a cut point using list length or a fixed pointer gap.
- [92. Reverse Linked List II](https://leetcode.com/problems/reverse-linked-list-ii/): change links within a bounded section of a singly linked list.
- [189. Rotate Array](https://leetcode.com/problems/rotate-array/): the same modulo reduction applies to a contiguous array, although the in-place reversal technique is different.

## Source code and references

- Problem statement and constraints: [LeetCode 61](https://leetcode.com/problems/rotate-list/).
- Source file locations supplied for this article: `kotlin/0061-rotate-list.kt` and `python/0061-rotate-list.py`.

The Kotlin and Python snippets above are the exact implementations supplied for this article. The repository files could not be independently fetched during preparation, so no direct source-file links or repository verification claim are made.
