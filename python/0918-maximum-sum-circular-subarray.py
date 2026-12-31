# 918. Maximum Sum Circular Subarray
# https://leetcode.com/problems/maximum-sum-circular-subarray/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Run Kadane once for the best normal subarray and once for the smallest one.
#   A wrapping subarray is the total minus the smallest subarray in the middle.
#   If every number is negative that would leave an empty subarray, so return
#   the normal Kadane maximum instead.
#
# Complexity: O(n) time, O(1) space

class Solution:
    def maxSubarraySumCircular(self, nums: list[int]) -> int:
        total = cur_max = cur_min = 0
        best = worst = nums[0]
        for x in nums:
            total += x
            cur_max = max(x, cur_max + x)
            best = max(best, cur_max)
            cur_min = min(x, cur_min + x)
            worst = min(worst, cur_min)
        if best < 0:
            return best
        return max(best, total - worst)
