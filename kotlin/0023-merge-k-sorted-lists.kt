// 23. Merge k Sorted Lists
// https://leetcode.com/problems/merge-k-sorted-lists/
// Difficulty: Hard
// List: Top Interview 150
//
// Approach:
//   Keep a min-heap of the current head of each list, stored as (value, index,
//   node) so nodes are never compared directly. Pop the smallest node, append it
//   to the result, and push its next node if there is one. Stop when the heap
//   is empty.
//
// Complexity: O(n log k) time, O(k) auxiliary space for the heap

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
