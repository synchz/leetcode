# 150. Evaluate Reverse Polish Notation
# https://leetcode.com/problems/evaluate-reverse-polish-notation/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Walk the tokens with a stack of numbers. A number is pushed. An operator pops
#   the right and left operands, applies the operation, and pushes the result.
#   Division truncates toward zero. The last value on the stack is the answer.
#
# Complexity: time O(n), space O(n)


class Solution:
    def evalRPN(self, tokens: List[str]) -> int:
        stack = []
        for t in tokens:
            if t in "+-*/" and len(t) == 1:
                b = stack.pop()
                a = stack.pop()
                if t == "+":
                    stack.append(a + b)
                elif t == "-":
                    stack.append(a - b)
                elif t == "*":
                    stack.append(a * b)
                else:
                    stack.append(int(a / b))
            else:
                stack.append(int(t))
        return stack[-1]
