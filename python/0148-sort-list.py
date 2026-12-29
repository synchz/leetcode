# 148. Sort List
# https://leetcode.com/problems/sort-list/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Merge sort. An empty list or a single node is already sorted. Otherwise
#   split the list in half with slow and fast pointers, sort each half, then
#   merge the two sorted halves into one list.
#
# Complexity: O(n log n) time, O(log n) auxiliary space for the recursion

# Definition for singly-linked list.
# class ListNode:
#     def __init__(self, val=0, next=None):
#         self.val = val
#         self.next = next
class Solution:
    def sortList(self, head: Optional[ListNode]) -> Optional[ListNode]:
        if head is None or head.next is None:
            return head

        slow, fast = head, head.next
        while fast and fast.next:
            slow = slow.next
            fast = fast.next.next
        second = slow.next
        slow.next = None

        return self.merge(self.sortList(head), self.sortList(second))

    def merge(self, a: Optional[ListNode], b: Optional[ListNode]) -> Optional[ListNode]:
        dummy = ListNode()
        tail = dummy
        while a and b:
            if a.val <= b.val:
                tail.next = a
                a = a.next
            else:
                tail.next = b
                b = b.next
            tail = tail.next
        tail.next = a or b
        return dummy.next
