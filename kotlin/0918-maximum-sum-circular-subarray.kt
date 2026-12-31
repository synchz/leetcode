// 918. Maximum Sum Circular Subarray
// https://leetcode.com/problems/maximum-sum-circular-subarray/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Run Kadane once for the best normal subarray and once for the smallest one.
//   A wrapping subarray is the total minus the smallest subarray in the middle.
//   If every number is negative that would leave an empty subarray, so return
//   the normal Kadane maximum instead.
//
// Complexity: O(n) time, O(1) space

class Solution {
    fun maxSubarraySumCircular(nums: IntArray): Int {
        var total = 0
        var curMax = 0
        var curMin = 0
        var best = nums[0]
        var worst = nums[0]
        for (x in nums) {
            total += x
            curMax = maxOf(x, curMax + x)
            best = maxOf(best, curMax)
            curMin = minOf(x, curMin + x)
            worst = minOf(worst, curMin)
        }
        if (best < 0) return best
        return maxOf(best, total - worst)
    }
}
