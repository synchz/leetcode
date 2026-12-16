// 92. Reverse Linked List II
// https://leetcode.com/problems/reverse-linked-list-ii/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Put a dummy node before the head and walk to the node just before position
//   left. Then repeatedly take the node after the current one and move it to
//   the front of the sublist, right - left times.
//
// Complexity: time O(n), space O(1)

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
