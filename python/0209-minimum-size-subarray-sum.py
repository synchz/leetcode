# 209. Minimum Size Subarray Sum
# https://leetcode.com/problems/minimum-size-subarray-sum/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Keep a sliding window with a running sum. Grow it to the right, and
#   while the sum is at least the target, record the window length and
#   shrink it from the left. The smallest recorded length is the answer.
#
# Complexity: time O(n), space O(1)

from typing import List


class Solution:
    def minSubArrayLen(self, target: int, nums: List[int]) -> int:
        left = 0
        total = 0
        best = len(nums) + 1
        for right in range(len(nums)):
            total += nums[right]
            while total >= target:
                best = min(best, right - left + 1)
                total -= nums[left]
                left += 1
        return 0 if best == len(nums) + 1 else best
