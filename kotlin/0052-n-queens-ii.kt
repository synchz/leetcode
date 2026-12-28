// 52. N-Queens II
// https://leetcode.com/problems/n-queens-ii/
// Difficulty: Hard
// List: Top Interview 150
//
// Approach:
//   Backtrack row by row, tracking used columns and both diagonals in boolean
//   arrays (row - col + n - 1 and row + col index the diagonals). Place a queen
//   only where its column and diagonals are free, recurse to the next row, then
//   undo. Each time all n rows are filled, count one solution.
//
// Complexity: O(n!) time, O(n) space

class Solution {
    fun totalNQueens(n: Int): Int {
        val cols = BooleanArray(n)
        val diag = BooleanArray(2 * n - 1)
        val anti = BooleanArray(2 * n - 1)
        var count = 0

        fun backtrack(row: Int) {
            if (row == n) {
                count++
                return
            }
            for (col in 0 until n) {
                val d = row - col + n - 1
                val a = row + col
                if (cols[col] || diag[d] || anti[a]) continue
                cols[col] = true
                diag[d] = true
                anti[a] = true
                backtrack(row + 1)
                cols[col] = false
                diag[d] = false
                anti[a] = false
            }
        }

        backtrack(0)
        return count
    }
}
