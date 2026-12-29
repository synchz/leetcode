// 79. Word Search
// https://leetcode.com/problems/word-search/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Start a depth-first search from every cell that matches word[0]. While a
//   cell is on the current path, mark it as used and try its four neighbors for
//   the next character, then restore it on the way back. Return true as soon as
//   the whole word is matched.
//
// Complexity: O(m * n * 3^L) time, O(L) auxiliary space for the recursion

class Solution {
    fun exist(board: Array<CharArray>, word: String): Boolean {
        val rows = board.size
        val cols = board[0].size

        fun dfs(r: Int, c: Int, i: Int): Boolean {
            if (i == word.length) return true
            if (r < 0 || r >= rows || c < 0 || c >= cols || board[r][c] != word[i]) {
                return false
            }
            val saved = board[r][c]
            board[r][c] = '#'
            val found = dfs(r + 1, c, i + 1) || dfs(r - 1, c, i + 1) ||
                dfs(r, c + 1, i + 1) || dfs(r, c - 1, i + 1)
            board[r][c] = saved
            return found
        }

        for (r in 0 until rows) {
            for (c in 0 until cols) {
                if (board[r][c] == word[0] && dfs(r, c, 0)) return true
            }
        }
        return false
    }
}
