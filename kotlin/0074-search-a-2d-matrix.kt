// 74. Search a 2D Matrix
// https://leetcode.com/problems/search-a-2d-matrix/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   The rows laid end to end form one sorted list of m * n values. Binary search
//   over indexes 0 until m * n, reading index mid at row mid / n and column
//   mid % n.
//
// Complexity: O(log(m * n)) time, O(1) space

class Solution {
    fun searchMatrix(matrix: Array<IntArray>, target: Int): Boolean {
        val n = matrix[0].size
        var lo = 0
        var hi = matrix.size * n - 1
        while (lo <= hi) {
            val mid = (lo + hi) / 2
            val value = matrix[mid / n][mid % n]
            when {
                value == target -> return true
                value < target -> lo = mid + 1
                else -> hi = mid - 1
            }
        }
        return false
    }
}
