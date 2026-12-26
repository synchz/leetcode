# 17. Letter Combinations of a Phone Number
# https://leetcode.com/problems/letter-combinations-of-a-phone-number/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Map each digit from 2 to 9 to its keypad letters and build combinations
#   with backtracking. At each index, append one letter for the current digit,
#   recurse to the next index, and pop the letter on return. When the index
#   reaches the input length, record the built string.
#
# Complexity: O(n * 4^n) time, O(n) auxiliary space (excluding output)

class Solution:
    def letterCombinations(self, digits: str) -> List[str]:
        if not digits:
            return []

        keypad = {
            "2": "abc",
            "3": "def",
            "4": "ghi",
            "5": "jkl",
            "6": "mno",
            "7": "pqrs",
            "8": "tuv",
            "9": "wxyz",
        }
        result = []
        path = []

        def backtrack(index: int) -> None:
            if index == len(digits):
                result.append("".join(path))
                return
            for ch in keypad[digits[index]]:
                path.append(ch)
                backtrack(index + 1)
                path.pop()

        backtrack(0)
        return result
