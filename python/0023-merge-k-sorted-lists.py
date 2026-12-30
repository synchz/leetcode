# 23. Merge k Sorted Lists
# https://leetcode.com/problems/merge-k-sorted-lists/
# Difficulty: Hard
# List: Top Interview 150
#
# Approach:
#   Keep a min-heap of the current head of each list, stored as (value, index,
#   node) so nodes are never compared directly. Pop the smallest node, append it
#   to the result, and push its next node if there is one. Stop when the heap
#   is empty.
#
# Complexity: O(n log k) time, O(k) auxiliary space for the heap

import heapq


# Definition for singly-linked list.
# class ListNode:
#     def __init__(self, val=0, next=None):
#         self.val = val
#         self.next = next
class Solution:
    def mergeKLists(self, lists: List[Optional[ListNode]]) -> Optional[ListNode]:
        heap = []
        for i, node in enumerate(lists):
            if node:
                heap.append((node.val, i, node))
        heapq.heapify(heap)

        dummy = ListNode()
        tail = dummy
        while heap:
            _, i, node = heapq.heappop(heap)
            tail.next = node
            tail = node
            if node.next:
                heapq.heappush(heap, (node.next.val, i, node.next))
        return dummy.next
