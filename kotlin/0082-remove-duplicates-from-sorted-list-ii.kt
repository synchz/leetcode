// 82. Remove Duplicates from Sorted List II
// https://leetcode.com/problems/remove-duplicates-from-sorted-list-ii/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Keep a dummy node before the head and a pointer to the last kept node. When
//   the current node has the same value as the next one, skip the whole run of
//   that value and link past it. Otherwise keep the node and move on.
//
// Complexity: time O(n), space O(1)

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
