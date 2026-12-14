# 2. Add Two Numbers
# https://leetcode.com/problems/add-two-numbers/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Walk both lists together with a carry. Add the two digits and the carry,
#   append the last digit to a new list behind a dummy head, and carry the rest.
#   Keep going until both lists and the carry are used up.
#
# Complexity: time O(max(m, n)), space O(max(m, n))


class Solution:
    def addTwoNumbers(self, l1: Optional[ListNode], l2: Optional[ListNode]) -> Optional[ListNode]:
        dummy = ListNode(0)
        tail = dummy
        carry = 0
        while l1 or l2 or carry:
            total = (l1.val if l1 else 0) + (l2.val if l2 else 0) + carry
            carry, digit = divmod(total, 10)
            tail.next = ListNode(digit)
            tail = tail.next
            l1 = l1.next if l1 else None
            l2 = l2.next if l2 else None
        return dummy.next
