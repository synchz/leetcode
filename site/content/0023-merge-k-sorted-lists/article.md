---
title: "Merge k Sorted Lists: Why the Heap Needs Only One Node per List"
cover: lc23-cover.png
source: article.md
---

With up to 10,000 input nodes, LeetCode 23 gives each input list one useful property: its values are already sorted. The next output node must be the smallest among the current heads. There is no need to search the remaining nodes until their predecessors have been selected.

## Understand the problem

[LeetCode 23: Merge k Sorted Lists](https://leetcode.com/problems/merge-k-sorted-lists/) is a Hard linked list problem. Given an array of sorted singly linked lists, return a single linked list containing every input node value in nondecreasing order.

The official example is:

```text
lists = [[1, 4, 5], [1, 3, 4], [2, 6]]
result = [1, 1, 2, 3, 4, 4, 5, 6]
```

The constraints allow up to 10,000 list slots, at most 500 nodes in any individual list, at most 10,000 nodes overall, and values between -10,000 and 10,000 inclusive. Empty lists and repeated values are valid. The inputs can be treated as disjoint, acyclic lists.

Let `k` be the number of input list slots, `n` the total node count, and `h` the number of nonempty lists at initialization. Then `h <= min(k, n)`. The expected interfaces are `mergeKLists(lists: Array<ListNode?>): ListNode?` in Kotlin and `mergeKLists(self, lists: List[Optional[ListNode]]) -> Optional[ListNode]` in Python.

## Start with the work a simple solution repeats

Collect every value, sort the collection and build a new linked list. This approach works regardless of whether the input lists are sorted. It scans k slots, copies n values, sorts them in O(n log n) time in the worst case and allocates n output nodes. The auxiliary collection takes O(n) space, in addition to the new output nodes.

We can also scan all k current heads for every output node. That uses the input ordering and can reconnect existing nodes, but a full scan costs O(k) per selection. The worst case is O(k + nk) time. If the input head array can be overwritten, the scan needs O(1) additional working space; copying that array instead costs O(k).

Both approaches do more work than necessary. The first sorts information whose local order is already known. The second repeatedly searches candidates just to find their minimum.

## Keep the current heads in a min-heap

Use a priority queue containing one entry per active list:

```text
(value, list index, node reference)
```

The value determines which entry comes out first. The index resolves ties between lists, so Python never needs to compare two ListNode objects. The reference lets us append the actual node and find its successor.

Initially, the heap contains (1, 0), (1, 1) and (2, 2). The smallest value is 1, and index 0 wins the tie. After that node is removed, its successor 4 becomes the candidate for list 0. The other lists have not advanced.

The algorithm maintains a dummy node and a tail pointer:

1. Insert the first node from every nonempty list.
2. While the heap contains entries, remove its minimum.
3. Set `tail.next` to that node, then move `tail` to it.
4. If the selected node has a successor, insert the successor with the same list index. Otherwise that list contributes no further entries.

When the heap is empty, return `dummy.next`. A dummy node avoids a special case for the first append and remains outside the returned list.

## Walk through the merge

The table lists heap candidates in priority order for readability. A binary heap's internal array is not necessarily sorted. Each item is written as value:index, and the output column is the committed prefix through `tail`, not any unprocessed suffix still temporarily linked to it.

| Step | Pop | Successor inserted | Heap after insertion | Committed output |
|---|---|---|---|---|
| 0 | None | Initial heads | 1:0, 1:1, 2:2 | [] |
| 1 | 1:0 | 4:0 | 1:1, 2:2, 4:0 | [1] |
| 2 | 1:1 | 3:1 | 2:2, 3:1, 4:0 | [1, 1] |
| 3 | 2:2 | 6:2 | 3:1, 4:0, 6:2 | [1, 1, 2] |
| 4 | 3:1 | 4:1 | 4:0, 4:1, 6:2 | [1, 1, 2, 3] |
| 5 | 4:0 | 5:0 | 4:1, 5:0, 6:2 | [1, 1, 2, 3, 4] |
| 6 | 4:1 | None | 5:0, 6:2 | [1, 1, 2, 3, 4, 4] |
| 7 | 5:0 | None | 6:2 | [1, 1, 2, 3, 4, 4, 5] |
| 8 | 6:2 | None | Empty | [1, 1, 2, 3, 4, 4, 5, 6] |

After step 4, which of the two nodes containing 4 is selected next? The comparator uses list index 0 before index 1. Popping 4:0 inserts 5:0, so 4:1 remains the next minimum. Equal values are retained rather than deduplicated.

![Animated flowchart showing heap decisions, the selected node, its successor and the committed output for all eight selections.](assets/lc23-heap-merge.gif)

The heap contains fewer entries as lists run out. It never grows beyond the number of initially nonempty lists.

## Kotlin implementation

The repository uses Java's `PriorityQueue` with a comparator on the first two fields of each triple. The import below makes the dependency explicit when compiling outside the judge.

```kotlin
import java.util.PriorityQueue

class Solution {
    fun mergeKLists(lists: Array<ListNode?>): ListNode? {
        val heap = PriorityQueue<Triple<Int, Int, ListNode>>(
            compareBy<Triple<Int, Int, ListNode>> { it.first }.thenBy { it.second }
        )
        for ((i, node) in lists.withIndex()) {
            if (node != null) heap.add(Triple(node.`val`, i, node))
        }

        val dummy = ListNode(0)
        var tail = dummy
        while (heap.isNotEmpty()) {
            val (_, i, node) = heap.poll()
            tail.next = node
            tail = node
            val next = node.next
            if (next != null) heap.add(Triple(next.`val`, i, next))
        }
        return dummy.next
    }
}
```

`compareBy` orders by value and `thenBy` orders by list index. This avoids subtraction in the comparator and does not require ListNode to implement Comparable.

At each poll, destructuring ignores the stored value because the node already carries it. The index remains necessary for the successor. `tail.next = node` reconnects the existing node, and `tail = node` advances the output boundary before its original next reference is read.

## Python implementation

Python builds the initial array of triples and calls `heapq.heapify` once. The following includes explicit typing imports; LeetCode supplies the ListNode definition in both languages.

```python
from typing import List, Optional
import heapq

# Definition for singly-linked list.
# class ListNode:
#     def __init__(self, val=0, next=None):
#         self.val = val
#         self.next = next
class Solution:
    def mergeKLists(self, lists: List[Optional[ListNode]]) -> Optional[ListNode]:
        heap = []
        for i, node in enumerate(lists):
            if node:
                heap.append((node.val, i, node))
        heapq.heapify(heap)

        dummy = ListNode()
        tail = dummy
        while heap:
            _, i, node = heapq.heappop(heap)
            tail.next = node
            tail = node
            if node.next:
                heapq.heappush(heap, (node.next.val, i, node.next))
        return dummy.next
```

Python compares tuples lexicographically. If two values match, it compares their indices. Since the heap contains at most one entry for any list index, the comparison stops before it reaches the ListNode.

This detail matters for duplicate values. A tuple containing only `(value, node)` can raise a TypeError when two heads have equal values. Replacing the list index with a unique counter is another valid approach.

Both implementations relink input nodes rather than allocate a copy of each value. During merging, the current tail may still point to its original unprocessed successor. That successor is the one read for insertion into the heap. The next append overwrites that link if necessary. The final selected node has no successor, so the returned list terminates naturally. Do not clear `node.next` before saving the successor.

## Why the heap always gives the right node

At the start of each loop iteration, the heap contains precisely the first unprocessed node of every list that still has nodes. The committed prefix ending at `tail` contains each previously removed node exactly once, in nondecreasing order.

This holds initially: every nonempty list contributes its head and the output prefix is empty.

Suppose it holds before an iteration. Because each input list is sorted, no later unprocessed node in a list can have a value smaller than its current candidate. The minimum candidate is therefore also a global minimum among all remaining nodes. Appending it preserves the sorted order of the prefix.

After removing the candidate, inserting only its successor restores the first unprocessed node invariant. If its successor is null, that list has been exhausted and needs no candidate. No other list changes position.

Each iteration consumes exactly one input node, so the loop terminates after n iterations. At termination, there are no candidates and therefore no remaining nodes. The prefix contains every input node once and is sorted, which is the required result.

## Derive the complexity

The initialization scans k input slots. At most h entries are present in the heap. Let L = log2(max(2, h)), which keeps the bound meaningful when h is zero or one.

Kotlin inserts initial nodes one by one, costing O(k + hL) time. Python heapifies the h collected entries in linear time, so its setup costs O(k + h).

There are exactly n removals and n - h successor insertions after initialization. Each heap operation costs O(L) in the worst case and each pointer update takes constant time. Since h is at most n, the total worst-case time for both implementations is O(k + nL). The usual O(n log k) shorthand assumes the scan cost is not dominant and k is at least two. With one nonempty list, the actual run takes O(k + n) time.

The heap uses O(h) auxiliary space, and the dummy and tail require O(1) additional space. Thus auxiliary space is O(h + 1), bounded by O(k + 1). The n-node output is built by reusing input nodes; neither implementation allocates n new list nodes. Temporary tuple or triple allocations occur over the run, but at most h entries remain live in the heap at once.

| Approach | Worst-case time | Auxiliary space |
|---|---|---|
| Collect values and sort | O(k + n log(max(2, n))) | O(n + 1), plus newly allocated output |
| Scan all k heads | O(k + nk) | O(1) if head array may be changed |
| Min-heap | O(k + nL) | O(h + 1) |
| Balanced pairwise merging of nonempty lists | O(k + nL) | O(h + 1) with a compact working array |

The last approach first collects the h nonempty heads, then merges them two at a time in balanced rounds. Each node participates in at most ceil(log2(h)) rounds when h is greater than one. The two-list merge can reuse nodes with constant working space, while the compact head array requires O(h) references.

## Edge cases and common mistakes

| Input | Expected result | What it checks |
|---|---|---|
| [] | [] | No input slots |
| [[]] | [] | One empty list |
| [[], [2], []] | [2] | Skip empty heads |
| [[-3, -1], [-2, 0]] | [-3, -2, -1, 0] | Negative values |
| [[1, 1], [1]] | [1, 1, 1] | Ties within and between lists |
| [[-10000], [10000]] | [-10000, 10000] | Value bounds |
| [[1, 2, 3]] | [1, 2, 3] | A single active list |

A common mistake is adding every node to the priority queue before merging. The result can still be sorted, but the queue may now hold n entries. The method loses the O(h) space bound and performs O(n log(max(2, n))) heap work.

Another mistake is pushing the successor before removing the current entry when using list indices as the tie breaker. That can briefly put two entries from the same list into the queue, potentially forcing Python to compare nodes when their values match. Pop first, then append and replenish.

## When would pairwise merging be preferable?

For linked lists already available in memory, balanced pairwise merging is a reasonable alternative. It uses sequential pointer traversal and avoids allocating a tuple or triple per node. The heap approach is especially natural when the next smallest item is needed incrementally, such as merging several independently sorted streams, because it only needs a single candidate from each active source. For a stream, fetching the successor replaces reading node.next.

If the caller needs its input lists unchanged, neither supplied solution meets that extra requirement. Allocate new output nodes instead, account for the O(n) output allocation and avoid modifying the original pointers.

## Source code

- [Official problem and constraints](https://leetcode.com/problems/merge-k-sorted-lists/)
- [Kotlin solution](https://github.com/synchz/leetcode/blob/main/kotlin/0023-merge-k-sorted-lists.kt)
- [Python solution](https://github.com/synchz/leetcode/blob/main/python/0023-merge-k-sorted-lists.py)
