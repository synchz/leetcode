# 155. Min Stack
# https://leetcode.com/problems/min-stack/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Keep a second stack where each entry is the smallest value seen so far at that
#   depth. Push the smaller of the new value and the current minimum, pop both
#   together, and read the minimum from the top of the second stack.
#
# Complexity: time O(1) per operation, space O(n)


class MinStack:

    def __init__(self):
        self.stack = []
        self.mins = []

    def push(self, val: int) -> None:
        self.stack.append(val)
        self.mins.append(val if not self.mins else min(val, self.mins[-1]))

    def pop(self) -> None:
        self.stack.pop()
        self.mins.pop()

    def top(self) -> int:
        return self.stack[-1]

    def getMin(self) -> int:
        return self.mins[-1]
