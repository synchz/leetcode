# 55. Jump Game
# https://leetcode.com/problems/jump-game/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Greedy: track the farthest index reachable so far. If the scan reaches
#   an index beyond that, the end cannot be reached.
#
# Complexity: time O(n), space O(1)

class Solution:
    def canJump(self, nums: List[int]) -> bool:
        farthest = 0
        for i in range(len(nums)):
            if i > farthest:
                return False
            farthest = max(farthest, i + nums[i])
        return True
