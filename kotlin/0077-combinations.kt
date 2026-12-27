// 77. Combinations
// https://leetcode.com/problems/combinations/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Build combinations with backtracking, choosing numbers in increasing order
//   from 1 to n. Add a number, recurse starting from the next one, then remove
//   it. Stop a branch early when the numbers left cannot fill the remaining
//   slots. When the path holds k numbers, record a copy.
//
// Complexity: O(k * C(n, k)) time, O(k) auxiliary space (excluding output)

class Solution {
    fun combine(n: Int, k: Int): List<List<Int>> {
        val result = mutableListOf<List<Int>>()
        val path = mutableListOf<Int>()

        fun backtrack(start: Int) {
            if (path.size == k) {
                result.add(path.toList())
                return
            }
            val need = k - path.size
            for (num in start..n - need + 1) {
                path.add(num)
                backtrack(num + 1)
                path.removeAt(path.size - 1)
            }
        }

        backtrack(1)
        return result
    }
}
