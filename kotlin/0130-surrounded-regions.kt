// 130. Surrounded Regions
// https://leetcode.com/problems/surrounded-regions/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Any 'O' connected to the grid border cannot be captured. Run iterative BFS from
//   every 'O' on the four borders and mark reachable 'O' cells as safe ('#'). Then
//   scan the board to flip remaining 'O' cells to 'X' and restore '#' back to 'O'.
//
// Complexity: O(m*n) time, O(m*n) space in the worst case

class Solution {
    fun solve(board: Array<CharArray>): Unit {
        if (board.isEmpty() || board[0].isEmpty()) return
        val rows = board.size
        val cols = board[0].size
        val queue = ArrayDeque<Pair<Int, Int>>()

        fun mark(r: Int, c: Int) {
            if (board[r][c] == 'O') {
                board[r][c] = '#'
                queue.addLast(r to c)
            }
        }

        for (r in 0 until rows) {
            mark(r, 0)
            mark(r, cols - 1)
        }
        for (c in 0 until cols) {
            mark(0, c)
            mark(rows - 1, c)
        }

        val dirs = arrayOf(intArrayOf(1, 0), intArrayOf(-1, 0), intArrayOf(0, 1), intArrayOf(0, -1))
        while (queue.isNotEmpty()) {
            val (r, c) = queue.removeFirst()
            for (d in dirs) {
                val nr = r + d[0]
                val nc = c + d[1]
                if (nr in 0 until rows && nc in 0 until cols && board[nr][nc] == 'O') {
                    board[nr][nc] = '#'
                    queue.addLast(nr to nc)
                }
            }
        }

        for (r in 0 until rows) {
            for (c in 0 until cols) {
                if (board[r][c] == 'O') {
                    board[r][c] = 'X'
                } else if (board[r][c] == '#') {
                    board[r][c] = 'O'
                }
            }
        }
    }
}
