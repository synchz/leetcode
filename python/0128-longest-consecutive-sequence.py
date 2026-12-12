# 128. Longest Consecutive Sequence
# https://leetcode.com/problems/longest-consecutive-sequence/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Put all numbers in a set. Only start counting from a number whose
#   predecessor is not in the set, then walk upward while the next number exists.
#   Each number is visited a constant number of times.
#
# Complexity: time O(n), space O(n)

from typing import List


class Solution:
    def longestConsecutive(self, nums: List[int]) -> int:
        seen = set(nums)
        best = 0
        for num in seen:
            if num - 1 not in seen:
                current = num
                length = 1
                while current + 1 in seen:
                    current += 1
                    length += 1
                best = max(best, length)
        return best
