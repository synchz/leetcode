# 19. Remove Nth Node From End of List
# https://leetcode.com/problems/remove-nth-node-from-end-of-list/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Put a dummy node before the head. Move a fast pointer n + 1 steps ahead,
#   then move fast and slow together until fast runs off the end. Slow now sits
#   just before the node to remove, so skip it in one pass.
#
# Complexity: time O(n), space O(1)


class Solution:
    def removeNthFromEnd(self, head: Optional[ListNode], n: int) -> Optional[ListNode]:
        dummy = ListNode(0, head)
        fast = slow = dummy
        for _ in range(n + 1):
            fast = fast.next
        while fast:
            fast = fast.next
            slow = slow.next
        slow.next = slow.next.next
        return dummy.next
