# 189. Rotate Array
# https://leetcode.com/problems/rotate-array/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Reduce k modulo n, reverse the whole list, then reverse the first k
#   items and the remaining n - k items separately.
#
# Complexity: time O(n), space O(n) for the slice copies

class Solution:
    def rotate(self, nums: List[int], k: int) -> None:
        n = len(nums)
        k %= n
        # reverse all, then each part
        nums.reverse()
        nums[:k] = nums[:k][::-1]
        nums[k:] = nums[k:][::-1]
