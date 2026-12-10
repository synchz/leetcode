// 48. Rotate Image
// https://leetcode.com/problems/rotate-image/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Transpose the matrix in place by swapping matrix[i][j] with matrix[j][i]
//   above the diagonal, then reverse each row. Together the two steps turn
//   the image 90 degrees clockwise without a second matrix.
//
// Complexity: time O(n^2), space O(1) extra

class Solution {
    fun rotate(matrix: Array<IntArray>) {
        val n = matrix.size
        for (i in 0 until n) {
            for (j in i + 1 until n) {
                val temp = matrix[i][j]
                matrix[i][j] = matrix[j][i]
                matrix[j][i] = temp
            }
        }
        for (row in matrix) {
            row.reverse()
        }
    }
}
