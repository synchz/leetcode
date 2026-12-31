# 74. Search a 2D Matrix
# https://leetcode.com/problems/search-a-2d-matrix/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   The rows laid end to end form one sorted list of m * n values. Binary search
#   over indexes 0 until m * n, reading index mid at row mid / n and column
#   mid % n.
#
# Complexity: O(log(m * n)) time, O(1) space

class Solution:
    def searchMatrix(self, matrix: list[list[int]], target: int) -> bool:
        n = len(matrix[0])
        lo, hi = 0, len(matrix) * n - 1
        while lo <= hi:
            mid = (lo + hi) // 2
            value = matrix[mid // n][mid % n]
            if value == target:
                return True
            if value < target:
                lo = mid + 1
            else:
                hi = mid - 1
        return False
