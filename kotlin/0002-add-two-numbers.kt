// 2. Add Two Numbers
// https://leetcode.com/problems/add-two-numbers/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Walk both lists together with a carry. Add the two digits and the carry,
//   append the last digit to a new list behind a dummy head, and carry the rest.
//   Keep going until both lists and the carry are used up.
//
// Complexity: time O(max(m, n)), space O(max(m, n))

class Solution {
    fun addTwoNumbers(l1: ListNode?, l2: ListNode?): ListNode? {
        val dummy = ListNode(0)
        var tail = dummy
        var a = l1
        var b = l2
        var carry = 0
        while (a != null || b != null || carry != 0) {
            val sum = (a?.`val` ?: 0) + (b?.`val` ?: 0) + carry
            carry = sum / 10
            tail.next = ListNode(sum % 10)
            tail = tail.next!!
            a = a?.next
            b = b?.next
        }
        return dummy.next
    }
}
