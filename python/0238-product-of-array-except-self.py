# 238. Product of Array Except Self
# https://leetcode.com/problems/product-of-array-except-self/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   First pass stores the prefix product of everything left of i in result.
#   Second pass walks right to left with a running suffix product and
#   multiplies it in, so no division is needed.
#
# Complexity: time O(n), space O(1) extra besides the output array

class Solution:
    def productExceptSelf(self, nums: list[int]) -> list[int]:
        n = len(nums)
        result = [1] * n
        for i in range(1, n):
            result[i] = result[i - 1] * nums[i - 1]
        suffix = 1
        for i in range(n - 1, -1, -1):
            result[i] *= suffix
            suffix *= nums[i]
        return result
