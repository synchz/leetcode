# 219. Contains Duplicate II
# https://leetcode.com/problems/contains-duplicate-ii/
# Difficulty: Easy
# List: Top Interview 150
#
# Approach:
#   Store the last index where each value was seen in a map.
#   When a value shows up again, check if the gap to its last index is at most k.
#
# Complexity: time O(n), space O(n)

from typing import List


class Solution:
    def containsNearbyDuplicate(self, nums: List[int], k: int) -> bool:
        last_index = {}
        for i, num in enumerate(nums):
            if num in last_index and i - last_index[num] <= k:
                return True
            last_index[num] = i
        return False
