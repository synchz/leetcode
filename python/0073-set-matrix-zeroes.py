# 73. Set Matrix Zeroes
# https://leetcode.com/problems/set-matrix-zeroes/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Use the first row and first column as markers. Remember separately
#   whether the first row and first column had a zero, mark the rest, then
#   zero the cells whose row or column is marked.
#
# Complexity: time O(m*n), space O(1) extra

from typing import List


class Solution:
    def setZeroes(self, matrix: List[List[int]]) -> None:
        m, n = len(matrix), len(matrix[0])
        first_row = any(matrix[0][j] == 0 for j in range(n))
        first_col = any(matrix[i][0] == 0 for i in range(m))
        for i in range(1, m):
            for j in range(1, n):
                if matrix[i][j] == 0:
                    matrix[i][0] = 0
                    matrix[0][j] = 0
        for i in range(1, m):
            for j in range(1, n):
                if matrix[i][0] == 0 or matrix[0][j] == 0:
                    matrix[i][j] = 0
        if first_row:
            for j in range(n):
                matrix[0][j] = 0
        if first_col:
            for i in range(m):
                matrix[i][0] = 0
