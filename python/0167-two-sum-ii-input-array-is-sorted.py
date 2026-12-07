# 167. Two Sum II - Input Array Is Sorted
# https://leetcode.com/problems/two-sum-ii-input-array-is-sorted/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Start one pointer at each end of the sorted array. If the pair sums to
#   less than the target move the left pointer up, if more move the right
#   pointer down, until the pair matches.
#
# Complexity: time O(n), space O(1)

class Solution:
    def twoSum(self, numbers: List[int], target: int) -> List[int]:
        left, right = 0, len(numbers) - 1
        while left < right:
            total = numbers[left] + numbers[right]
            if total == target:
                return [left + 1, right + 1]
            if total < target:
                left += 1
            else:
                right -= 1
        return []
