# 11. Container With Most Water
# https://leetcode.com/problems/container-with-most-water/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Start one pointer at each end and compute the area between them. Keep
#   the best area seen, then move the pointer at the shorter line inward,
#   since moving the taller one can never give a larger area.
#
# Complexity: time O(n), space O(1)

class Solution:
    def maxArea(self, height: list[int]) -> int:
        left, right = 0, len(height) - 1
        best = 0
        while left < right:
            area = min(height[left], height[right]) * (right - left)
            if area > best:
                best = area
            if height[left] < height[right]:
                left += 1
            else:
                right -= 1
        return best
