// 22. Generate Parentheses
// https://leetcode.com/problems/generate-parentheses/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Build the string one character at a time, tracking how many open and close
//   parentheses have been used. Add "(" while open < n, and add ")" only while
//   close < open so the prefix stays valid. When the length hits 2n, record it.
//
// Complexity: O(4^n / sqrt(n)) time, O(n) auxiliary space (excluding output)

class Solution {
    fun generateParenthesis(n: Int): List<String> {
        val result = mutableListOf<String>()
        val sb = StringBuilder()

        fun backtrack(open: Int, close: Int) {
            if (sb.length == 2 * n) {
                result.add(sb.toString())
                return
            }
            if (open < n) {
                sb.append('(')
                backtrack(open + 1, close)
                sb.deleteCharAt(sb.length - 1)
            }
            if (close < open) {
                sb.append(')')
                backtrack(open, close + 1)
                sb.deleteCharAt(sb.length - 1)
            }
        }

        backtrack(0, 0)
        return result
    }
}
