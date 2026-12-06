# 42. Trapping Rain Water
# https://leetcode.com/problems/trapping-rain-water/
# Difficulty: Hard
# List: Top Interview 150
#
# Approach:
#   Two pointers from both ends, tracking the tallest wall seen on each side.
#   Move the pointer at the shorter wall: if it is below that side's max, the
#   difference is trapped water, otherwise update the max.
#
# Complexity: time O(n), space O(1)

class Solution:
    def trap(self, height: List[int]) -> int:
        left = 0
        right = len(height) - 1
        left_max = 0
        right_max = 0
        water = 0
        while left < right:
            if height[left] < height[right]:
                if height[left] >= left_max:
                    left_max = height[left]
                else:
                    water += left_max - height[left]
                left += 1
            else:
                if height[right] >= right_max:
                    right_max = height[right]
                else:
                    water += right_max - height[right]
                right -= 1
        return water
