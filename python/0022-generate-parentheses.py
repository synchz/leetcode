# 22. Generate Parentheses
# https://leetcode.com/problems/generate-parentheses/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Build the string one character at a time, tracking how many open and close
#   parentheses have been used. Add "(" while open < n, and add ")" only while
#   close < open so the prefix stays valid. When the length hits 2n, record it.
#
# Complexity: O(4^n / sqrt(n)) time, O(n) auxiliary space (excluding output)

class Solution:
    def generateParenthesis(self, n: int) -> List[str]:
        result = []
        path = []

        def backtrack(open_count: int, close_count: int) -> None:
            if len(path) == 2 * n:
                result.append("".join(path))
                return
            if open_count < n:
                path.append("(")
                backtrack(open_count + 1, close_count)
                path.pop()
            if close_count < open_count:
                path.append(")")
                backtrack(open_count, close_count + 1)
                path.pop()

        backtrack(0, 0)
        return result
