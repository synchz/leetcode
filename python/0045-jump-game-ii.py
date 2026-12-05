# 45. Jump Game II
# https://leetcode.com/problems/jump-game-ii/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Greedy BFS by levels: currentEnd is the edge of the range reachable
#   with the current number of jumps, farthest is the edge of the next one.
#   Each time the scan hits currentEnd, take a jump and extend the range.
#
# Complexity: time O(n), space O(1)

class Solution:
    def jump(self, nums: List[int]) -> int:
        jumps = 0
        current_end = 0
        farthest = 0
        for i in range(len(nums) - 1):
            farthest = max(farthest, i + nums[i])
            if i == current_end:
                jumps += 1
                current_end = farthest
        return jumps
