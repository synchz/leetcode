// 6. Zigzag Conversion
// https://leetcode.com/problems/zigzag-conversion/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Keep one string per row and walk down and up the rows, bouncing at the
//   first and last row. Append each character to its current row, then join
//   the rows.
//
// Complexity: time O(n), space O(n)

class Solution {
    fun convert(s: String, numRows: Int): String {
        if (numRows == 1 || numRows >= s.length) return s
        val rows = Array(numRows) { StringBuilder() }
        var row = 0
        var step = 1
        for (ch in s) {
            rows[row].append(ch)
            if (row == 0) step = 1
            else if (row == numRows - 1) step = -1
            row += step
        }
        return rows.joinToString("") { it.toString() }
    }
}
