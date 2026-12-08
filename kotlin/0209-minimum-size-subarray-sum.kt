// 209. Minimum Size Subarray Sum
// https://leetcode.com/problems/minimum-size-subarray-sum/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Keep a sliding window with a running sum. Grow it to the right, and
//   while the sum is at least the target, record the window length and
//   shrink it from the left. The smallest recorded length is the answer.
//
// Complexity: time O(n), space O(1)

class Solution {
    fun minSubArrayLen(target: Int, nums: IntArray): Int {
        var left = 0
        var sum = 0
        var best = Int.MAX_VALUE
        for (right in nums.indices) {
            sum += nums[right]
            while (sum >= target) {
                best = minOf(best, right - left + 1)
                sum -= nums[left]
                left++
            }
        }
        return if (best == Int.MAX_VALUE) 0 else best
    }
}
