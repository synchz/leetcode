---
title: "LeetCode 82: Remove Duplicates from Sorted List II"
cover: lc082-cover.png
source: article.md
---

**Medium · Top Interview 150 · Linked List · Two Pointers**

The important distinction in this problem is what happens to a value that appears more than once. We remove every node in that run. Keeping one copy, as in the easier version of this problem, is incorrect.

A dummy node handles the case where the first run is duplicated. A pointer named `prev` always stays on the last node that is known to be safe to keep. The scan pointer `curr` examines each run and either keeps one node or skips the entire run.

![LeetCode 82 cover. Duplicate runs are removed from a sorted linked list, leaving only values that appear once.](assets/lc082-cover.png)

## Problem statement

Given the head of a sorted singly linked list, remove every value that occurs more than once. Return the remaining list, preserving its original order.

For example:

```text
Input:  1 → 2 → 3 → 3 → 4 → 4 → 5
Output: 1 → 2 → 5
```

Both copies of `3` and both copies of `4` are removed. The output contains only values whose frequency in the original list was exactly one.

The second official example is:

```text
Input:  1 → 1 → 1 → 2 → 3
Output: 2 → 3
```

The constraints are small, with at most 300 nodes and values between -100 and 100. The useful property is that the list is already sorted. Equal values are adjacent, so one traversal can inspect a complete group without a frequency map or a second pass. [Problem statement and constraints](https://leetcode.com/problems/remove-duplicates-from-sorted-list-ii/).

## What makes this different from Remove Duplicates from Sorted List

LeetCode 83 keeps one occurrence of each value. LeetCode 82 removes the whole group when its size is greater than one.

For `[1, 1, 2, 3, 3]`, problem 83 returns `[1, 2, 3]`. This problem returns `[2]`.

That changes the pointer update. When a duplicate group is found, `prev` must not move into the group. It remains attached to the last retained node until `curr` reaches the first node after the group.

## The pointer model

The algorithm uses a dummy node and two pointers.

- `dummy` sits before the original head. Its `next` points to the input list. It gives the algorithm a predecessor even when the original head must be removed.
- `prev` points to the last node that is confirmed to belong in the result. Initially, that is `dummy`.
- `curr` scans the input. It either identifies a singleton node or walks past an entire duplicate run.

The key rule is that `prev` advances only when `curr` is a singleton. When a duplicate run is found, `curr` moves beyond the run and `prev.next` is changed to that new position.

This separates two responsibilities. `curr` discovers which nodes can stay. `prev` maintains the output chain.

## Deriving the single-pass algorithm

At each iteration, inspect `curr` and its next node.

**Case 1: the next node has a different value, or does not exist.**

The current value appears exactly once in the remaining scan. Keep this node by advancing `prev` to `curr`, then move `curr` to the next node.

**Case 2: the next node has the same value.**

The current value is duplicated. Save it as `v`, then advance `curr` while its value remains equal to `v`. When the loop ends, `curr` is either `null` or the first node with a different value.

Now connect `prev.next` directly to `curr`. Do not advance `prev`. The removed nodes are no longer reachable from the result chain.

The check for `curr.next` is important. A final node with no next node is a singleton and must be kept.

## Walk through the example

Use the first official example:

```text
dummy → 1 → 2 → 3 → 3 → 4 → 4 → 5
         ↑
        curr
prev = dummy
```

The scan starts at `1`. Since the next value is `2`, the node is unique. Both pointers advance in the normal way.

| Step | `prev` before | `curr` | Decision | `prev` after | Result chain |
| --- | --- | --- | --- | --- | --- |
| 1 | dummy | 1 | Keep 1 | 1 | 1 |
| 2 | 1 | 2 | Keep 2 | 2 | 1 → 2 |
| 3 | 2 | 3 | Skip the full run of 3 | 2 | 1 → 2 |
| 4 | 2 | 4 | Skip the full run of 4 | 2 | 1 → 2 |
| 5 | 2 | 5 | Keep 5 | 5 | 1 → 2 → 5 |

At step 3, `curr` advances over both `3` nodes. It stops at the first `4`. The assignment `prev.next = curr` changes the link from node `2` directly to node `4`. The `prev` pointer still references node `2`.

The same operation removes both `4` nodes. `curr` then points to `5`, and `prev` is still `2`. Because `5` has no next node, it is unique. The algorithm advances `prev` to `5` and finishes.

![Animated pointer trace for LeetCode 82. The scan keeps singleton values, skips complete duplicate runs, and reconnects the last retained node to the next distinct value.](assets/lc082-operation-flow.gif)

*The animation follows the exact sample input. Red nodes belong to duplicate runs. The `prev` pointer stays on the last retained node while `curr` moves beyond each run.*

The final return is `dummy.next`, which now points to `1 → 2 → 5`.

## Kotlin solution

The Kotlin implementation uses the judge-provided `ListNode` type. The backtick escaped property name `` `val` `` is required because `val` is a Kotlin keyword.

```kotlin
class Solution {
    fun deleteDuplicates(head: ListNode?): ListNode? {
        val dummy = ListNode(0)
        dummy.next = head
        var prev: ListNode = dummy
        var curr = head
        while (curr != null) {
            if (curr.next != null && curr.next!!.`val` == curr.`val`) {
                val v = curr.`val`
                while (curr != null && curr.`val` == v) {
                    curr = curr.next
                }
                prev.next = curr
            } else {
                prev = curr
                curr = curr.next
            }
        }
        return dummy.next
    }
}
```

The first condition detects a duplicate run by comparing the current node with its successor. The inner loop consumes every node with that value. Once it stops, `curr` is already positioned at the next candidate, so the outer loop does not need another increment after the relink.

The `curr.next!!` access is guarded by `curr.next != null`. The null assertion is therefore safe for this condition, although Kotlin smart-cast limitations around mutable properties are why the original code uses it.

The assignment `prev.next = curr` is the actual removal operation. No node allocation or value copying is needed for the retained nodes.

## Python solution

The Python version follows the same pointer transitions. `ListNode(0, head)` initializes the dummy node and its link in one call.

```python
class Solution:
    def deleteDuplicates(self, head: Optional[ListNode]) -> Optional[ListNode]:
        dummy = ListNode(0, head)
        prev = dummy
        curr = head
        while curr:
            if curr.next and curr.next.val == curr.val:
                v = curr.val
                while curr and curr.val == v:
                    curr = curr.next
                prev.next = curr
            else:
                prev = curr
                curr = curr.next
        return dummy.next
```

LeetCode provides `ListNode` and the `Optional` type in its Python environment. For a standalone file, import `Optional` from `typing` and provide the usual `ListNode` definition.

Python treats a non-null node as truthy, so `while curr` and `if curr.next` perform the null checks. The inner `while curr and ...` checks `curr` before reading its value, which is necessary because a duplicate run may extend to the end of the list.

## Correctness argument

The invariant is:

> `prev` always points to the final node in the retained prefix, and every node reachable from `dummy.next` before `curr` is either a confirmed singleton or is linked to the next unprocessed candidate without including a duplicate run.

Initially, the retained prefix is empty. `prev` is `dummy`, and `dummy.next` points to the original head, so the invariant holds.

Assume the invariant holds at the start of an iteration.

If `curr.next` has a different value, sorted order tells us that the current value cannot appear later in the list. The current node is therefore a singleton. Advancing `prev` to `curr` extends the retained prefix by exactly that node, and advancing `curr` moves to the next unprocessed node.

If `curr.next` has the same value, sorted order guarantees that every occurrence of this value forms one contiguous run. The inner loop advances `curr` past the entire run. Linking `prev.next` to `curr` excludes every node in that run while preserving the order of the retained prefix. `prev` remains unchanged, so it still points to the last retained node.

Each iteration either advances `curr` by one node or advances it across an entire duplicate run. Since `curr` never moves backward, the scan terminates after reaching `null`. At termination, every input value has been classified. The chain starting at `dummy.next` contains exactly the values that occurred once, in sorted order.

## Complexity analysis

Let `n` be the number of nodes in the input list.

| Work | Time |
| --- | --- |
| Create the dummy node | `O(1)` |
| Scan singleton nodes | At most `O(n)` total |
| Skip duplicate runs | At most `O(n)` total across all runs |
| Relink retained nodes | `O(1)` per duplicate run |

**Time complexity: `O(n)`.** The nested loop does not make the algorithm quadratic. Every node is visited by `curr` once. The outer loop resumes at the first node after a duplicate run, so skipped nodes are not scanned again.

**Auxiliary space: `O(1)`.** The algorithm allocates one dummy node and uses two pointers plus one saved value. It does not build a map, array, or replacement list. The result reuses the original nodes, so output storage is not counted as additional algorithm space.

The input limit of 300 nodes is small, but the linear pointer solution is still preferable to counting frequencies and rebuilding the list. The sorted property already gives us the grouping needed to decide whether each value survives.

## Edge cases

| Input | Expected output | Reason |
| --- | --- | --- |
| `[]` | `[]` | The empty list returns through `dummy.next`. |
| `[1]` | `[1]` | A single node is unique. |
| `[1,1]` | `[]` | The only run is duplicated, including the head. |
| `[1,1,1]` | `[]` | A run with three occurrences is removed in full. |
| `[1,2,2]` | `[1]` | A duplicate run at the tail is skipped. |
| `[1,1,2]` | `[2]` | A duplicate run at the head is skipped. |
| `[1,2,3]` | `[1,2,3]` | Every value is unique. |
| `[-2,-2,-1,0,0,3]` | `[-1,3]` | Negative values and zero follow the same comparison logic. |

## Common mistakes

**Keeping one node from a duplicate run.** That solves LeetCode 83, not this problem. Once a duplicate is detected, the inner loop must skip every node with that value.

**Moving `prev` while skipping.** If `prev` advances into a duplicate run, the algorithm can no longer reconnect the retained prefix correctly. Keep it at the last confirmed singleton.

**Forgetting the dummy node.** Without a dummy predecessor, removing the original head needs a separate code path. The dummy makes head deletion the same pointer update as deletion in the middle.

**Advancing `curr` twice after skipping.** The inner loop already leaves `curr` at the next distinct value. An extra advance would silently skip a candidate that might be unique.

**Treating the final node as a duplicate.** A node with `next == null` has no equal successor. It is a singleton and must be kept.

## Trade-offs and interview follow-ups

A frequency map followed by a reconstruction pass is easy to reason about, but it uses `O(n)` extra space and performs more work than necessary. The input is sorted, so duplicate groups are already adjacent. Scanning each group once and relinking the existing nodes is the more direct implementation.

A useful follow-up is to adapt the same pattern to remove values that occur more than `k` times. The sorted order still groups equal values, but the run scan needs a count. Keep the group only when its size satisfies the new rule.

Another follow-up is LeetCode 83. The pointer structure is similar, but its duplicate branch keeps one node from each run rather than skipping the entire run. That difference is the core requirement to clarify before coding.

## Related problems

- [LeetCode 83: Remove Duplicates from Sorted List](https://leetcode.com/problems/remove-duplicates-from-sorted-list/), keep one occurrence of each value.
- [LeetCode 21: Merge Two Sorted Lists](https://leetcode.com/problems/merge-two-sorted-lists/), build a sorted chain by relinking nodes.
- [LeetCode 19: Remove Nth Node From End of List](https://leetcode.com/problems/remove-nth-node-from-end-of-list/), use a dummy predecessor to simplify head removal.

## Source code

The article uses the verified implementations in the repository:

- [Kotlin source](https://github.com/synchz/leetcode/blob/main/kotlin/0082-remove-duplicates-from-sorted-list-ii.kt)
- [Python source](https://github.com/synchz/leetcode/blob/main/python/0082-remove-duplicates-from-sorted-list-ii.py)
- [LeetCode problem 82](https://leetcode.com/problems/remove-duplicates-from-sorted-list-ii/)

The two solution files were fetched from the public repository and their method bodies match the supplied code.

## Static visual fallback

If the animated GIF does not play in the publishing surface, use the static trace below.

![Static fallback showing the final retained chain after both duplicate runs have been skipped.](assets/lc082-flow-trace.png)
