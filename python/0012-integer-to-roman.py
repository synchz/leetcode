# 12. Integer to Roman
# https://leetcode.com/problems/integer-to-roman/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Walk the values from largest to smallest, including the six subtractive
#   pairs like 900 and 4. While the number is at least the current value,
#   append its symbol and subtract it.
#
# Complexity: time O(1), space O(1) (at most 15 symbols)

class Solution:
    def intToRoman(self, num: int) -> str:
        values = [1000, 900, 500, 400, 100, 90, 50, 40, 10, 9, 5, 4, 1]
        symbols = ["M", "CM", "D", "CD", "C", "XC", "L", "XL", "X", "IX", "V", "IV", "I"]
        result = []
        for value, symbol in zip(values, symbols):
            while num >= value:
                result.append(symbol)
                num -= value
        return "".join(result)
