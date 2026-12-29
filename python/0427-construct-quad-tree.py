# 427. Construct Quad Tree
# https://leetcode.com/problems/construct-quad-tree/
# Difficulty: Medium
# List: Top Interview 150
#
# Approach:
#   Build a 2D prefix sum so the number of ones in any square is O(1). Recurse
#   on squares: if the count is 0 or equals the area the square is a leaf,
#   otherwise split it into four quadrants and build each one.
#
# Complexity: O(n^2) time, O(n^2) space for the prefix sum

"""
# Definition for a QuadTree node.
class Node:
    def __init__(self, val, isLeaf, topLeft, topRight, bottomLeft, bottomRight):
        self.val = val
        self.isLeaf = isLeaf
        self.topLeft = topLeft
        self.topRight = topRight
        self.bottomLeft = bottomLeft
        self.bottomRight = bottomRight
"""
class Solution:
    def construct(self, grid: List[List[int]]) -> 'Node':
        n = len(grid)
        pre = [[0] * (n + 1) for _ in range(n + 1)]
        for i in range(n):
            for j in range(n):
                pre[i + 1][j + 1] = grid[i][j] + pre[i][j + 1] + pre[i + 1][j] - pre[i][j]

        def build(r: int, c: int, size: int) -> 'Node':
            ones = pre[r + size][c + size] - pre[r][c + size] - pre[r + size][c] + pre[r][c]
            if ones == 0 or ones == size * size:
                return Node(ones > 0, True, None, None, None, None)
            half = size // 2
            return Node(
                True,
                False,
                build(r, c, half),
                build(r, c + half, half),
                build(r + half, c, half),
                build(r + half, c + half, half),
            )

        return build(0, 0, n)
