// 17. Letter Combinations of a Phone Number
// https://leetcode.com/problems/letter-combinations-of-a-phone-number/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Map each digit from 2 to 9 to its keypad letters and build combinations
//   with backtracking. At each index, append one letter for the current digit,
//   recurse to the next index, and pop the letter on return. When the index
//   reaches the input length, record the built string.
//
// Complexity: O(n * 4^n) time, O(n) auxiliary space (excluding output)

class Solution {
    fun letterCombinations(digits: String): List<String> {
        if (digits.isEmpty()) return emptyList()

        val keypad = mapOf(
            '2' to "abc",
            '3' to "def",
            '4' to "ghi",
            '5' to "jkl",
            '6' to "mno",
            '7' to "pqrs",
            '8' to "tuv",
            '9' to "wxyz"
        )
        val result = mutableListOf<String>()
        val path = StringBuilder()

        fun backtrack(index: Int) {
            if (index == digits.length) {
                result.add(path.toString())
                return
            }
            val letters = keypad[digits[index]] ?: return
            for (ch in letters) {
                path.append(ch)
                backtrack(index + 1)
                path.deleteCharAt(path.length - 1)
            }
        }

        backtrack(0)
        return result
    }
}
