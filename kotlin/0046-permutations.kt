// 46. Permutations
// https://leetcode.com/problems/permutations/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Build permutations with backtracking and a used array. At each step, pick
//   a number that is not used yet, mark it, recurse, then unmark it and remove
//   it from the path. When the path length equals the input length, record a
//   copy.
//
// Complexity: O(n * n!) time, O(n) auxiliary space (excluding output)

class Solution {
    fun permute(nums: IntArray): List<List<Int>> {
        val result = mutableListOf<List<Int>>()
        val path = mutableListOf<Int>()
        val used = BooleanArray(nums.size)

        fun backtrack() {
            if (path.size == nums.size) {
                result.add(path.toList())
                return
            }
            for (i in nums.indices) {
                if (used[i]) continue
                used[i] = true
                path.add(nums[i])
                backtrack()
                path.removeAt(path.size - 1)
                used[i] = false
            }
        }

        backtrack()
        return result
    }
}
