# 452. Minimum Number of Arrows to Burst Balloons
# https://leetcode.com/problems/minimum-number-of-arrows-to-burst-balloons/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Sort the balloons by end position. Shoot at the end of the first balloon and
#   only shoot again when the next balloon starts after the last arrow.
#
# Complexity: time O(n log n), space O(1) extra

from typing import List


class Solution:
    def findMinArrowShots(self, points: List[List[int]]) -> int:
        points.sort(key=lambda x: x[1])
        arrows = 1
        last = points[0][1]
        for start, end in points[1:]:
            if start > last:
                arrows += 1
                last = end
        return arrows
