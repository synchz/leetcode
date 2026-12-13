# 57. Insert Interval
# https://leetcode.com/problems/insert-interval/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Keep the intervals that end before the new one, merge every interval that
#   overlaps it by widening start and end, then add the rest unchanged.
#
# Complexity: time O(n), space O(n)

from typing import List


class Solution:
    def insert(self, intervals: List[List[int]], newInterval: List[int]) -> List[List[int]]:
        result = []
        start, end = newInterval
        i = 0
        while i < len(intervals) and intervals[i][1] < start:
            result.append(intervals[i])
            i += 1
        while i < len(intervals) and intervals[i][0] <= end:
            start = min(start, intervals[i][0])
            end = max(end, intervals[i][1])
            i += 1
        result.append([start, end])
        while i < len(intervals):
            result.append(intervals[i])
            i += 1
        return result
