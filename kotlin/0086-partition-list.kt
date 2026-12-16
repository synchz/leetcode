// 86. Partition List
// https://leetcode.com/problems/partition-list/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Walk the list once, moving each node to the tail of one of two dummy-headed
//   lists: one for values less than x, one for values greater than or equal to x.
//   Cut off the end of the second list, then attach it after the first.
//
// Complexity: time O(n), space O(1)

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
