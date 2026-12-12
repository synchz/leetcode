# 202. Happy Number
# https://leetcode.com/problems/happy-number/
# Difficulty: Easy
# List: Top Interview 150
#
# Approach:
#   Repeatedly replace the number with the sum of squares of its digits.
#   Keep a set of values already seen; if we reach 1 the number is happy,
#   and if a value repeats we are in a cycle and it is not.
#
# Complexity: time O(log n) per step with a short cycle, space O(log n)

class Solution:
    def isHappy(self, n: int) -> bool:
        seen = set()
        current = n
        while current != 1 and current not in seen:
            seen.add(current)
            total = 0
            while current > 0:
                digit = current % 10
                total += digit * digit
                current //= 10
            current = total
        return current == 1
