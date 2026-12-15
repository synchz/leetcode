# 138. Copy List with Random Pointer
# https://leetcode.com/problems/copy-list-with-random-pointer/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Make one pass to create a copy of every node in a hash map keyed by the
#   original node. Make a second pass to wire next and random on each copy by
#   looking up the mapped nodes.
#
# Complexity: time O(n), space O(n)


class Solution:
    def copyRandomList(self, head: 'Optional[Node]') -> 'Optional[Node]':
        if not head:
            return None
        copies = {}
        cur = head
        while cur:
            copies[cur] = Node(cur.val)
            cur = cur.next
        cur = head
        while cur:
            copy = copies[cur]
            copy.next = copies.get(cur.next)
            copy.random = copies.get(cur.random)
            cur = cur.next
        return copies[head]
