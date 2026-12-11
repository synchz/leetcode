// 289. Game of Life
// https://leetcode.com/problems/game-of-life/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Encode the next state in the same board: bit 2 holds the next state
//   and bit 1 the current one. Count live neighbours using the current bit,
//   then shift every cell right once to get the new board.
//
// Complexity: time O(m*n), space O(1) extra

class Solution {
    fun gameOfLife(board: Array<IntArray>): Unit {
        val m = board.size
        val n = board[0].size
        for (i in 0 until m) {
            for (j in 0 until n) {
                var live = 0
                for (di in -1..1) {
                    for (dj in -1..1) {
                        if (di == 0 && dj == 0) continue
                        val x = i + di
                        val y = j + dj
                        if (x in 0 until m && y in 0 until n) {
                            live += board[x][y] and 1
                        }
                    }
                }
                if (board[i][j] == 1 && (live == 2 || live == 3)) {
                    board[i][j] = 3
                } else if (board[i][j] == 0 && live == 3) {
                    board[i][j] = 2
                }
            }
        }
        for (i in 0 until m) {
            for (j in 0 until n) {
                board[i][j] = board[i][j] shr 1
            }
        }
    }
}
