# 56. Merge Intervals
# https://leetcode.com/problems/merge-intervals/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Sort the intervals by start. Walk through them and either start a new
#   merged interval or extend the last one when the current start overlaps it.
#
# Complexity: time O(n log n), space O(n)

from typing import List


class Solution:
    def merge(self, intervals: List[List[int]]) -> List[List[int]]:
        intervals.sort(key=lambda x: x[0])
        merged = []
        for start, end in intervals:
            if not merged or merged[-1][1] < start:
                merged.append([start, end])
            else:
                merged[-1][1] = max(merged[-1][1], end)
        return merged
