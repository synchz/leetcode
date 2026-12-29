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
