# 92. Reverse Linked List II
# https://leetcode.com/problems/reverse-linked-list-ii/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Put a dummy node before the head and walk to the node just before position
#   left. Then repeatedly take the node after the current one and move it to
#   the front of the sublist, right - left times.
#
# Complexity: time O(n), space O(1)


class Solution:
    def reverseBetween(self, head: Optional[ListNode], left: int, right: int) -> Optional[ListNode]:
        if not head or left == right:
            return head
        dummy = ListNode(0, head)
        prev = dummy
        for _ in range(left - 1):
            prev = prev.next
        curr = prev.next
        for _ in range(right - left):
            moved = curr.next
            curr.next = moved.next
            moved.next = prev.next
            prev.next = moved
        return dummy.next
