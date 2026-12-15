# 61. Rotate List
# https://leetcode.com/problems/rotate-list/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Walk to the tail to get the length, then link the tail to the head to make
#   a ring. Cut the ring after node n - (k % n) so the next node becomes the
#   new head.
#
# Complexity: time O(n), space O(1)


class Solution:
    def rotateRight(self, head: Optional[ListNode], k: int) -> Optional[ListNode]:
        if not head or not head.next or k == 0:
            return head
        n = 1
        tail = head
        while tail.next:
            tail = tail.next
            n += 1
        k %= n
        if k == 0:
            return head
        tail.next = head
        new_tail = head
        for _ in range(n - k - 1):
            new_tail = new_tail.next
        new_head = new_tail.next
        new_tail.next = None
        return new_head
