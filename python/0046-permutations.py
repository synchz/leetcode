# 46. Permutations
# https://leetcode.com/problems/permutations/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Build permutations with backtracking and a used array. At each step, pick
#   a number that is not used yet, mark it, recurse, then unmark it and remove
#   it from the path. When the path length equals the input length, record a
#   copy.
#
# Complexity: O(n * n!) time, O(n) auxiliary space (excluding output)

class Solution:
    def permute(self, nums: List[int]) -> List[List[int]]:
        result = []
        path = []
        used = [False] * len(nums)

        def backtrack() -> None:
            if len(path) == len(nums):
                result.append(path[:])
                return
            for i in range(len(nums)):
                if used[i]:
                    continue
                used[i] = True
                path.append(nums[i])
                backtrack()
                path.pop()
                used[i] = False

        backtrack()
        return result
