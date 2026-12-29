// 427. Construct Quad Tree
// https://leetcode.com/problems/construct-quad-tree/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Build a 2D prefix sum so the number of ones in any square is O(1). Recurse
//   on squares: if the count is 0 or equals the area the square is a leaf,
//   otherwise split it into four quadrants and build each one.
//
// Complexity: O(n^2) time, O(n^2) space for the prefix sum

/**
 * Definition for a QuadTree node.
 * class Node(var `val`: Boolean, var isLeaf: Boolean) {
 *     var topLeft: Node? = null
 *     var topRight: Node? = null
 *     var bottomLeft: Node? = null
 *     var bottomRight: Node? = null
 * }
 */
class Solution {
    private lateinit var pre: Array<IntArray>

    fun construct(grid: Array<IntArray>): Node? {
        val n = grid.size
        pre = Array(n + 1) { IntArray(n + 1) }
        for (i in 0 until n) {
            for (j in 0 until n) {
                pre[i + 1][j + 1] = grid[i][j] + pre[i][j + 1] + pre[i + 1][j] - pre[i][j]
            }
        }
        return build(0, 0, n)
    }

    private fun build(r: Int, c: Int, size: Int): Node {
        val ones = pre[r + size][c + size] - pre[r][c + size] - pre[r + size][c] + pre[r][c]
        if (ones == 0 || ones == size * size) {
            return Node(ones > 0, true)
        }
        val half = size / 2
        val node = Node(true, false)
        node.topLeft = build(r, c, half)
        node.topRight = build(r, c + half, half)
        node.bottomLeft = build(r + half, c, half)
        node.bottomRight = build(r + half, c + half, half)
        return node
    }
}
