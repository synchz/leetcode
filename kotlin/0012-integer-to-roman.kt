// 12. Integer to Roman
// https://leetcode.com/problems/integer-to-roman/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Walk the values from largest to smallest, including the six subtractive
//   pairs like 900 and 4. While the number is at least the current value,
//   append its symbol and subtract it.
//
// Complexity: time O(1), space O(1) (at most 15 symbols)

class Solution {
    fun intToRoman(num: Int): String {
        val values = intArrayOf(1000, 900, 500, 400, 100, 90, 50, 40, 10, 9, 5, 4, 1)
        val symbols = arrayOf("M", "CM", "D", "CD", "C", "XC", "L", "XL", "X", "IX", "V", "IV", "I")
        var n = num
        val sb = StringBuilder()
        for (i in values.indices) {
            while (n >= values[i]) {
                sb.append(symbols[i])
                n -= values[i]
            }
        }
        return sb.toString()
    }
}
