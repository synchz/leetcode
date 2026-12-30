// 53. Maximum Subarray
// https://leetcode.com/problems/maximum-subarray/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Kadane's algorithm. The best sum ending at index i is either nums[i] alone
//   or the best sum ending at i - 1 plus nums[i]. The answer is the largest of
//   these ending sums, which also handles arrays that are all negative.
//
// Complexity: O(n) time, O(1) space

class Solution {
    fun maxSubArray(nums: IntArray): Int {
        var current = nums[0]
        var best = nums[0]
        for (i in 1 until nums.size) {
            current = maxOf(nums[i], current + nums[i])
            best = maxOf(best, current)
        }
        return best
    }
}
