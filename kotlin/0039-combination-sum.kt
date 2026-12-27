// 39. Combination Sum
// https://leetcode.com/problems/combination-sum/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Sort the candidates, then backtrack from a start index. Each step may pick
//   the candidate at the current index again, so recurse with the same index.
//   Since the array is sorted, break as soon as a candidate exceeds the
//   remaining target. When the remaining target hits 0, record a copy.
//
// Complexity: O(N^(T/M + 1)) time, O(T/M) auxiliary space (excluding output)

class Solution {
    fun combinationSum(candidates: IntArray, target: Int): List<List<Int>> {
        val result = mutableListOf<List<Int>>()
        val path = mutableListOf<Int>()
        candidates.sort()

        fun backtrack(start: Int, remaining: Int) {
            if (remaining == 0) {
                result.add(path.toList())
                return
            }
            for (i in start until candidates.size) {
                val c = candidates[i]
                if (c > remaining) break
                path.add(c)
                backtrack(i, remaining - c)
                path.removeAt(path.size - 1)
            }
        }

        backtrack(0, target)
        return result
    }
}
