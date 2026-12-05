# 80. Remove Duplicates from Sorted Array II
# https://leetcode.com/problems/remove-duplicates-from-sorted-array-ii/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Two pointers: k marks the end of the kept prefix.
#   A value is kept if fewer than two items are kept so far, or if it
#   differs from the value two slots back in the kept prefix.
#
# Complexity: time O(n), space O(1)

class Solution:
    def removeDuplicates(self, nums: List[int]) -> int:
        k = 0
        for n in nums:
            if k < 2 or n != nums[k - 2]:
                nums[k] = n
                k += 1
        return k
