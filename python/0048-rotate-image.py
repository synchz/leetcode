# 48. Rotate Image
# https://leetcode.com/problems/rotate-image/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Transpose the matrix in place by swapping matrix[i][j] with matrix[j][i]
#   above the diagonal, then reverse each row. Together the two steps turn
#   the image 90 degrees clockwise without a second matrix.
#
# Complexity: time O(n^2), space O(1) extra

from typing import List


class Solution:
    def rotate(self, matrix: List[List[int]]) -> None:
        n = len(matrix)
        for i in range(n):
            for j in range(i + 1, n):
                matrix[i][j], matrix[j][i] = matrix[j][i], matrix[i][j]
        for row in matrix:
            row.reverse()
