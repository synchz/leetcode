// 61. Rotate List
// https://leetcode.com/problems/rotate-list/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Walk to the tail to get the length, then link the tail to the head to make
//   a ring. Cut the ring after node n - (k % n) so the next node becomes the
//   new head.
//
// Complexity: time O(n), space O(1)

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
