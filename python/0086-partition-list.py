# 86. Partition List
# https://leetcode.com/problems/partition-list/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Walk the list once, moving each node to the tail of one of two dummy-headed
#   lists: one for values less than x, one for values greater than or equal to x.
#   Cut off the end of the second list, then attach it after the first.
#
# Complexity: time O(n), space O(1)

# Definition for singly-linked list.
# class ListNode:
#     def __init__(self, val=0, next=None):
#         self.val = val
#         self.next = next
class Solution:
    def partition(self, head: Optional[ListNode], x: int) -> Optional[ListNode]:
        less_head = ListNode()
        more_head = ListNode()
        less, more = less_head, more_head
        cur = head
        while cur:
            if cur.val < x:
                less.next = cur
                less = cur
            else:
                more.next = cur
                more = cur
            cur = cur.next
        more.next = None
        less.next = more_head.next
        return less_head.next
