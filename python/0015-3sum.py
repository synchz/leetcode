# 15. 3Sum
# https://leetcode.com/problems/3sum/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Sort the array and fix the first number of the triplet. Use two
#   pointers on the rest to find pairs that complete the sum to zero,
#   moving them based on whether the total is below or above zero. Skip
#   duplicate values for the fixed number and both pointers.
#
# Complexity: time O(n^2), space O(log n) for the sort

class Solution:
    def threeSum(self, nums: list[int]) -> list[list[int]]:
        nums.sort()
        result = []
        n = len(nums)
        for i in range(n - 2):
            if i > 0 and nums[i] == nums[i - 1]:
                continue
            if nums[i] > 0:
                break
            left, right = i + 1, n - 1
            while left < right:
                total = nums[i] + nums[left] + nums[right]
                if total < 0:
                    left += 1
                elif total > 0:
                    right -= 1
                else:
                    result.append([nums[i], nums[left], nums[right]])
                    left += 1
                    right -= 1
                    while left < right and nums[left] == nums[left - 1]:
                        left += 1
                    while left < right and nums[right] == nums[right + 1]:
                        right -= 1
        return result
