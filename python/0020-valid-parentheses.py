# 20. Valid Parentheses
# https://leetcode.com/problems/valid-parentheses/
# Difficulty: Easy
# List: Top Interview 150
#
# Approach:
#   Push each opening bracket on a stack. On a closing bracket, the stack must be
#   non-empty and its top must be the matching opener, otherwise the string is
#   invalid. At the end the stack must be empty.
#
# Complexity: time O(n), space O(n)


class Solution:
    def isValid(self, s: str) -> bool:
        pairs = {")": "(", "]": "[", "}": "{"}
        stack = []
        for c in s:
            if c in pairs:
                if not stack or stack.pop() != pairs[c]:
                    return False
            else:
                stack.append(c)
        return not stack
