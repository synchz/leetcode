// 45. Jump Game II
// https://leetcode.com/problems/jump-game-ii/
// Difficulty: Medium
// List: Top Interview 150
//
// Approach:
//   Greedy BFS by levels: currentEnd is the edge of the range reachable
//   with the current number of jumps, farthest is the edge of the next one.
//   Each time the scan hits currentEnd, take a jump and extend the range.
//
// Complexity: time O(n), space O(1)

class Solution {
    fun jump(nums: IntArray): Int {
        var jumps = 0
        var currentEnd = 0
        var farthest = 0
        for (i in 0 until nums.size - 1) {
            farthest = maxOf(farthest, i + nums[i])
            if (i == currentEnd) {
                jumps++
                currentEnd = farthest
            }
        }
        return jumps
    }
}
