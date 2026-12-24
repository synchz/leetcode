// 909. Snakes and Ladders
// https://leetcode.com/problems/snakes-and-ladders/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Treat the board as squares 1..n*n and map each square number to its row and
//   column, accounting for the boustrophedon (alternating) row direction. Run a
//   BFS from square 1 where each move rolls 1 to 6 and follows a snake or ladder
//   if the landing square has one. The first time n*n is reached gives the
//   minimum number of moves, or -1 if it is never reached.
//
// Complexity: O(n^2) time, O(n^2) space

class Solution {
    fun snakesAndLadders(board: Array<IntArray>): Int {
        val n = board.size
        val target = n * n

        fun cell(k: Int): IntArray {
            val r = (k - 1) / n
            val c = (k - 1) % n
            val row = n - 1 - r
            val col = if (r % 2 == 0) c else n - 1 - c
            return intArrayOf(row, col)
        }

        val dist = IntArray(target + 1) { -1 }
        dist[1] = 0
        val q = ArrayDeque<Int>()
        q.addLast(1)
        while (q.isNotEmpty()) {
            val cur = q.removeFirst()
            if (cur == target) return dist[cur]
            for (next in cur + 1..minOf(cur + 6, target)) {
                val (r, c) = cell(next)
                val dest = if (board[r][c] != -1) board[r][c] else next
                if (dist[dest] == -1) {
                    dist[dest] = dist[cur] + 1
                    q.addLast(dest)
                }
            }
        }
        return -1
    }
}
