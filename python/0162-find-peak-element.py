# 162. Find Peak Element
# https://leetcode.com/problems/find-peak-element/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Binary search on the slope. If nums[mid] < nums[mid + 1], a peak exists to
#   the right, so move lo to mid + 1. Otherwise a peak is at mid or to the left,
#   so move hi to mid. When lo == hi, that index is a peak.
#
# Complexity: O(log n) time, O(1) space

class Solution:
    def findPeakElement(self, nums: list[int]) -> int:
        lo, hi = 0, len(nums) - 1
        while lo < hi:
            mid = (lo + hi) // 2
            if nums[mid] < nums[mid + 1]:
                lo = mid + 1
            else:
                hi = mid
        return lo
