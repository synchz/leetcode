// 36. Valid Sudoku
// https://leetcode.com/problems/valid-sudoku/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Track what each row, column and 3x3 box has already seen using sets.
//   Walk every filled cell and fail if its digit repeats in any of the three.
//   Box index is (row / 3) * 3 + col / 3.
//
// Complexity: time O(81), space O(81)

class Solution {
    fun isValidSudoku(board: Array<CharArray>): Boolean {
        val rows = Array(9) { mutableSetOf<Char>() }
        val cols = Array(9) { mutableSetOf<Char>() }
        val boxes = Array(9) { mutableSetOf<Char>() }
        for (r in 0 until 9) {
            for (c in 0 until 9) {
                val ch = board[r][c]
                if (ch == '.') continue
                val b = (r / 3) * 3 + c / 3
                if (!rows[r].add(ch) || !cols[c].add(ch) || !boxes[b].add(ch)) return false
            }
        }
        return true
    }
}
