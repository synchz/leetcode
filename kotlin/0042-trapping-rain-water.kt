// 42. Trapping Rain Water
// https://leetcode.com/problems/trapping-rain-water/
// Difficulty: Hard
// List: Top Interview 150
//
// Approach:
//   Two pointers from both ends, tracking the tallest wall seen on each side.
//   Move the pointer at the shorter wall: if it is below that side's max, the
//   difference is trapped water, otherwise update the max.
//
// Complexity: time O(n), space O(1)

class Solution {
    fun trap(height: IntArray): Int {
        var left = 0
        var right = height.size - 1
        var leftMax = 0
        var rightMax = 0
        var water = 0
        while (left < right) {
            if (height[left] < height[right]) {
                if (height[left] >= leftMax) {
                    leftMax = height[left]
                } else {
                    water += leftMax - height[left]
                }
                left++
            } else {
                if (height[right] >= rightMax) {
                    rightMax = height[right]
                } else {
                    water += rightMax - height[right]
                }
                right--
            }
        }
        return water
    }
}
