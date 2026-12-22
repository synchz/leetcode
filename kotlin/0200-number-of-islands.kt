// 200. Number of Islands
// https://leetcode.com/problems/number-of-islands/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Scan the grid. Each unvisited land cell starts a new island: count it, then flood
//   fill its connected land with an iterative stack, marking cells as water in place
//   so nothing is visited twice.
//
// Complexity: O(m*n) time, O(m*n) space in the worst case

class Solution {
    fun numIslands(grid: Array<CharArray>): Int {
        val rows = grid.size
        val cols = grid[0].size
        var count = 0
        val dirs = arrayOf(intArrayOf(1, 0), intArrayOf(-1, 0), intArrayOf(0, 1), intArrayOf(0, -1))
        for (r in 0 until rows) {
            for (c in 0 until cols) {
                if (grid[r][c] != '1') continue
                count++
                grid[r][c] = '0'
                val stack = ArrayDeque<IntArray>()
                stack.addLast(intArrayOf(r, c))
                while (stack.isNotEmpty()) {
                    val cur = stack.removeLast()
                    for (d in dirs) {
                        val nx = cur[0] + d[0]
                        val ny = cur[1] + d[1]
                        if (nx in 0 until rows && ny in 0 until cols && grid[nx][ny] == '1') {
                            grid[nx][ny] = '0'
                            stack.addLast(intArrayOf(nx, ny))
                        }
                    }
                }
            }
        }
        return count
    }
}
