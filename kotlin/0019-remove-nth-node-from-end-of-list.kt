// 19. Remove Nth Node From End of List
// https://leetcode.com/problems/remove-nth-node-from-end-of-list/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Put a dummy node before the head. Move a fast pointer n + 1 steps ahead,
//   then move fast and slow together until fast runs off the end. Slow now sits
//   just before the node to remove, so skip it in one pass.
//
// Complexity: time O(n), space O(1)

class Solution {
    fun removeNthFromEnd(head: ListNode?, n: Int): ListNode? {
        val dummy = ListNode(0)
        dummy.next = head
        var fast: ListNode? = dummy
        var slow: ListNode? = dummy
        repeat(n + 1) { fast = fast?.next }
        while (fast != null) {
            fast = fast?.next
            slow = slow?.next
        }
        slow?.next = slow?.next?.next
        return dummy.next
    }
}
