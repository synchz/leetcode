# 117. Populating Next Right Pointers in Each Node II
# https://leetcode.com/problems/populating-next-right-pointers-in-each-node-ii/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Walk each level from left to right using the next pointers already set on it.
#   While walking, chain the children into the level below behind a dummy head,
#   then move down to the first node of that new chain. No queue is needed.
#
# Complexity: time O(n), space O(1)

"""
# Definition for a Node.
class Node:
    def __init__(self, val: int = 0, left: 'Node' = None, right: 'Node' = None, next: 'Node' = None):
        self.val = val
        self.left = left
        self.right = right
        self.next = next
"""

class Solution:
    def connect(self, root: 'Node') -> 'Node':
        dummy = Node(0)
        head = root
        while head:
            dummy.next = None
            tail = dummy
            cur = head
            while cur:
                if cur.left:
                    tail.next = cur.left
                    tail = tail.next
                if cur.right:
                    tail.next = cur.right
                    tail = tail.next
                cur = cur.next
            head = dummy.next
        return root
