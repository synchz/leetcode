// 55. Jump Game
// https://leetcode.com/problems/jump-game/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Greedy: track the farthest index reachable so far. If the scan reaches
//   an index beyond that, the end cannot be reached.
//
// Complexity: time O(n), space O(1)

class Solution {
    fun canJump(nums: IntArray): Boolean {
        var farthest = 0
        for (i in nums.indices) {
            if (i > farthest) {
                return false
            }
            farthest = maxOf(farthest, i + nums[i])
        }
        return true
    }
}
