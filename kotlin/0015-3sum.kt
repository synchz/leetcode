// 15. 3Sum
// https://leetcode.com/problems/3sum/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Sort the array and fix the first number of the triplet. Use two
//   pointers on the rest to find pairs that complete the sum to zero,
//   moving them based on whether the total is below or above zero. Skip
//   duplicate values for the fixed number and both pointers.
//
// Complexity: time O(n^2), space O(log n) for the sort

class Solution {
    fun threeSum(nums: IntArray): List<List<Int>> {
        nums.sort()
        val result = mutableListOf<List<Int>>()
        val n = nums.size
        for (i in 0 until n - 2) {
            if (i > 0 && nums[i] == nums[i - 1]) continue
            if (nums[i] > 0) break
            var left = i + 1
            var right = n - 1
            while (left < right) {
                val total = nums[i] + nums[left] + nums[right]
                if (total < 0) {
                    left++
                } else if (total > 0) {
                    right--
                } else {
                    result.add(listOf(nums[i], nums[left], nums[right]))
                    left++
                    right--
                    while (left < right && nums[left] == nums[left - 1]) left++
                    while (left < right && nums[right] == nums[right + 1]) right--
                }
            }
        }
        return result
    }
}
