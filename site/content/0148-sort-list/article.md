---
title: "LeetCode 148: Sorting a Linked List by Reconnecting Nodes"
cover: lc148-cover.png
source: article.md
---

Merge sort on an array usually needs an extra buffer. A singly linked list gives us another option: we can merge two sorted halves by changing their `next` pointers.

The important distinction in LeetCode 148 is that avoiding a buffer does not automatically give us constant auxiliary space. The recursive implementation still needs a call stack.

## The problem

Given the first node of a singly linked list, reorder it by value from smallest to largest and return the new head.

For the input `[4, 2, 1, 3]`, the expected result is `[1, 2, 3, 4]`. Notice that the original head, the node containing 4, becomes the final node.

LeetCode permits an empty list and up to 50,000 nodes. Node values range from -100,000 to 100,000. The follow-up asks for O(n log n) time and O(1) auxiliary space, where n is the number of nodes.

## Why not sort an array?

We could traverse the list, collect its values in an array, sort the array, and write the values back. With a worst-case O(n log n) comparison sort, that takes O(n log n) time and at least O(n) extra storage. It also changes which value belongs to each original node.

Alternatively, store references to the nodes in an array, sort those references, and reconnect the nodes. This preserves node identity but still requires O(n) storage.

Insertion sort can reconnect nodes without an array, but finding each insertion position can take a scan of the sorted portion. With n insertions, the worst-case number of comparisons grows quadratically, O(n²).

A linked list is well suited to merge sort because merging only needs sequential access. I prefer it to insertion sort here because the input can contain 50,000 nodes and the worst-case running time matters.

## Divide the list, then merge the sorted parts

The recursive algorithm works in two stages.

**Split:** Start `slow` at `head` and `fast` at `head.next`. Move `slow` one node and `fast` two nodes while `fast` has a successor. When the loop ends, `slow` points to the last node of the left half. Save `slow.next` in `second` before setting `slow.next = null` (or `None` in Python). This creates two independent lists.

For two nodes, `fast` starts at the second node and the loop never runs. Cutting after `slow` therefore leaves one node on each side. Starting both pointers at the first node with this same loop condition and cut can leave the left half unchanged.

**Merge:** Recursively sort each half. Compare their first remaining nodes, append the smaller one, and advance the pointer for that half. A temporary dummy node simplifies the first append. The `tail` reference points to the last selected node; once either half is exhausted, connect the remaining list directly.

The dummy is not part of the result. Returning `dummy.next` gives the first original node in sorted order.

## Walkthrough: [4, 2, 1, 3]

The first split starts with `slow = 4` and `fast = 2`. After one iteration, `slow = 2` and `fast = 3`. Because node 3 has no successor, the loop stops. Saving node 1 as `second` and cutting after node 2 gives the halves `[4, 2]` and `[1, 3]`.

Each half splits again into singleton lists. A singleton is already sorted, so the recursive calls return immediately.

| Merge | First comparison | Appended remainder | Sorted result |
|---|---|---|---|
| [4] with [2] | 2 before 4 | [4] | [2, 4] |
| [1] with [3] | 1 before 3 | [3] | [1, 3] |

Both halves are now sorted. Predict the next choice: with left head 2 and right head 1, which pointer moves?

The right pointer moves because 1 is smaller than 2. The left pointer still refers to 2.

| Step | Left remaining | Right remaining | Selected prefix |
|---|---|---|---|
| Start | [2, 4] | [1, 3] | [] |
| Take 1 | [2, 4] | [3] | [1] |
| Take 2 | [4] | [3] | [1, 2] |
| Take 3 | [4] | [] | [1, 2, 3] |
| Attach remainder | [] | [] | [1, 2, 3, 4] |

The last row describes the completed output; the code links the remainder in one assignment rather than walking through it. During intermediate steps, the selected prefix ends at `tail`, whose old successor may still be attached until the next link is written.

![Animated split and merge trace for the list 4, 2, 1, 3, showing slow and fast pointers, recursive halves, and the selected merge prefix.](assets/lc148-merge-sort-flow.gif)

*The two pointer split creates independent lists. Merging then selects the smaller remaining head until one half is empty.*

## Kotlin solution

LeetCode supplies the `ListNode` type. The solution returns a nullable node reference, not an array.

```kotlin
// 148. Sort List
// https://leetcode.com/problems/sort-list/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Merge sort. An empty list or a single node is already sorted. Otherwise
//   split the list in half with slow and fast pointers, sort each half, then
//   merge the two sorted halves into one list.
//
// Complexity: O(n log n) time, O(log n) auxiliary space for the recursion

/**
 * Example:
 * var li = ListNode(5)
 * var v = li.`val`
 * Definition for singly-linked list.
 * class ListNode(var `val`: Int) {
 *     var next: ListNode? = null
 * }
 */
class Solution {
    fun sortList(head: ListNode?): ListNode? {
        if (head?.next == null) return head

        var slow: ListNode = head
        var fast: ListNode? = head.next
        while (fast?.next != null) {
            slow = slow.next!!
            fast = fast.next!!.next
        }
        val second = slow.next
        slow.next = null

        return merge(sortList(head), sortList(second))
    }

    private fun merge(a: ListNode?, b: ListNode?): ListNode? {
        val dummy = ListNode(0)
        var tail = dummy
        var l1 = a
        var l2 = b
        while (l1 != null && l2 != null) {
            if (l1.`val` <= l2.`val`) {
                tail.next = l1
                l1 = l1.next
            } else {
                tail.next = l2
                l2 = l2.next
            }
            tail = tail.next!!
        }
        tail.next = l1 ?: l2
        return dummy.next
    }
}
```

The base case also handles a null head. Kotlin can treat `head` as non-null after `if (head?.next == null) return head`.

The loop uses `slow.next!!` only when `fast` and `fast.next` exist. The slower pointer must have a successor at that point. In the merge loop, `tail.next!!` is safe because either `l1` or `l2` has just been attached.

The `val` property requires backticks in Kotlin because it is a language keyword. The last assignment uses the Elvis operator, `l1 ?: l2`, to connect whichever list remains.

## Python solution

LeetCode supplies `ListNode` and the typing context for `Optional`.

```python
# 148. Sort List
# https://leetcode.com/problems/sort-list/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Merge sort. An empty list or a single node is already sorted. Otherwise
#   split the list in half with slow and fast pointers, sort each half, then
#   merge the two sorted halves into one list.
#
# Complexity: O(n log n) time, O(log n) auxiliary space for the recursion

# Definition for singly-linked list.
# class ListNode:
#     def __init__(self, val=0, next=None):
#         self.val = val
#         self.next = next
class Solution:
    def sortList(self, head: Optional[ListNode]) -> Optional[ListNode]:
        if head is None or head.next is None:
            return head

        slow, fast = head, head.next
        while fast and fast.next:
            slow = slow.next
            fast = fast.next.next
        second = slow.next
        slow.next = None

        return self.merge(self.sortList(head), self.sortList(second))

    def merge(self, a: Optional[ListNode], b: Optional[ListNode]) -> Optional[ListNode]:
        dummy = ListNode()
        tail = dummy
        while a and b:
            if a.val <= b.val:
                tail.next = a
                a = a.next
            else:
                tail.next = b
                b = b.next
            tail = tail.next
        tail.next = a or b
        return dummy.next
```

Python uses `a` and `b` where Kotlin uses `l1` and `l2`. The conditions check node references, not node values, so a node containing 0 is handled like any other node. This relies on the ordinary truthiness of the supplied `ListNode` objects.

In both languages, equality selects the left node first. Because the halves represent contiguous sections of the original list, equal values preserve their original relative order.

## Why the algorithm is correct

For a list with zero or one node, the base case returns a sorted list without losing any node.

Assume recursive calls correctly sort every shorter list. For a list with at least two nodes, the slow and fast pointers divide it into nonempty halves whose lengths differ by at most one. Cutting the link partitions the original nodes without duplication. Both recursive calls work on strictly shorter lists, which establishes termination and lets us apply the assumption to each half.

While merging, the selected prefix from `dummy.next` through `tail` is sorted. It contains exactly the nodes consumed so far from the two sorted halves. Every unselected value is at least as large as the last selected value.

Each iteration attaches the smaller remaining head. Since both halves are sorted, no other unselected node can have a smaller value. Advancing that half maintains the invariant. Each iteration consumes one node, so the loop must end.

Once one half is empty, its counterpart is already sorted, and all its values are at least as large as the final selected value. Attaching the remainder completes a sorted sequence containing every original node exactly once. By induction, the full list is sorted. The equal-value choice also makes the sort stable.

## Time and space complexity

Let n be the number of nodes. Splitting a list of length m takes O(m) time because the fast pointer moves through the list. Merging its sorted halves also takes O(m) time in the worst case, despite the final O(1) remainder attachment.

The recursion creates approximately log₂(n) levels. At each level, the total number of nodes across all sublists is n, so the total work is O(n) per level. The recurrence is T(n) = T(floor(n/2)) + T(ceil(n/2)) + O(n), giving O(n log n) time. Even an already sorted list still goes through every split.

| Approach | Worst-case time | Auxiliary space |
|---|---|---|
| Array of values or node references | O(n log n), assuming a suitable sort | O(n) |
| Linked list insertion sort | O(n²) | O(1) |
| Recursive merge sort (shown) | O(n log n) | O(log n) |
| Iterative bottom-up merge sort | O(n log n) | O(1) |

The two implementations reuse all original nodes and need no output array. The merge helper allocates one temporary dummy per merge, which creates O(n) dummy allocations over the full execution, but only O(1) helper-local storage is live at a time. The recursive frames account for O(log n) peak auxiliary space, assuming ordinary reclamation of unreachable objects. The existing list itself occupies O(n) space and is not auxiliary storage.

## Edge cases and common mistakes

| Input | Expected result | What it checks |
|---|---|---|
| [] | [] | Null base case |
| [7] | [7] | Singleton base case |
| [2, 1] | [1, 2] | Split makes progress |
| [-1, 5, 3, 4, 0] | [-1, 0, 3, 4, 5] | Odd length and negative values |
| [2, 1, 2, 1] | [1, 1, 2, 2] | Duplicate keys |
| [1, 2, 3] | [1, 2, 3] | Already sorted list |
| [-100000, 100000] | [-100000, 100000] | Value bounds |

The most dangerous mistake is forgetting to disconnect the left half. Even if `second` points to the correct midpoint, the recursive call on `head` still sees the original list unless `slow.next` is cleared. On a two-node input, this can lead to recursion that never gets any smaller.

Another mistake is returning the original `head` instead of the head returned by `merge`. The original head may be in the middle or at the end of the sorted list.

## The constant-space follow-up

The recursive code above solves the main problem but does not satisfy its strict O(1) auxiliary-space follow-up.

For that requirement, count the nodes and merge adjacent runs of size 1, then 2, then 4, doubling the run size until it reaches n. In each pass, detach two runs, remember the start of the next pair, merge the runs using a few pointers, and connect the merged result to the previous output tail. Keep track of the merged tail so you can continue without rescanning the whole output.

Each pass visits O(n) nodes, and there are O(log n) passes. No recursive frames are needed, so the iterative bottom-up variant uses O(1) auxiliary space when it uses only a constant number of references and counters. For interviews, the recursive version is a useful starting point because correctness follows directly from the split and merge operations. Use the iterative variant when constant extra space is a hard requirement.

## References and solutions

- [LeetCode 148: Sort List](https://leetcode.com/problems/sort-list/)
- [Kotlin implementation](https://github.com/synchz/leetcode/blob/main/kotlin/0148-sort-list.kt)
- [Python implementation](https://github.com/synchz/leetcode/blob/main/python/0148-sort-list.py)
