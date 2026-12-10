// 54. Spiral Matrix
// https://leetcode.com/problems/spiral-matrix/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Keep four borders: top, bottom, left, right. Walk the top row, right
//   column, bottom row and left column in turn, shrinking the border after
//   each pass, until the borders cross.
//
// Complexity: time O(m * n), space O(1) extra

class Solution {
    fun spiralOrder(matrix: Array<IntArray>): List<Int> {
        val result = mutableListOf<Int>()
        var top = 0
        var bottom = matrix.size - 1
        var left = 0
        var right = matrix[0].size - 1
        while (top <= bottom && left <= right) {
            for (c in left..right) result.add(matrix[top][c])
            top++
            for (r in top..bottom) result.add(matrix[r][right])
            right--
            if (top <= bottom) {
                for (c in right downTo left) result.add(matrix[bottom][c])
                bottom--
            }
            if (left <= right) {
                for (r in bottom downTo top) result.add(matrix[r][left])
                left++
            }
        }
        return result
    }
}
